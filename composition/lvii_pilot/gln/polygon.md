# When every rotation misses a primitive direction

[Grouped contrasts](folded.md) · [LV signed diagrams](../../campaign55_oddmotion.md) · [LVI integer realizations](../../campaign56_physicalodd.md) · [Reconstruction](folded.py) · [Archived results](../../../artifacts/campaign57_pilot/gln_folded.json)

On twelve sites **two** full two-group readings suffice. On fourteen sites every two-group reading vanishes, and **22** three-group readings suffice. A change of group costs one at an adjacent cyclic edge. The least worst-case costs are six and eight respectively. Every grouping coming just from the cycles of a rotation misses all these signed directions. This qualifies the proposal to use a Frobenius permutation in [the six-release example](release.md). Which permutations are actually available matters.

## Primitive population differences

On $n=2m$ sites with $m\ge2$ write $w_S$ for a signed population difference on $m$-sets. Suppose
\[
 \sum_{S\supset A} w_S=0\quad(|A|=m-1).
\]
Summing down gives zero for every smaller marginal over the integers. Put $G(A)=\sum_{S\subseteq A} w_S$. Inclusion–exclusion gives
\[
 G(A^c)=\sum_{B\subseteq A}(-1)^{|B|}\sum_{S\supseteq B} w_S
       =(-1)^mG(A).
\]
Hence $G$ is zero off the middle layer and equals $w$ there. For a partition $\pi$ into $k$ blocks the signed count hitting them all is
\[
 H_\pi=\sum_{W\subseteq\pi}(-1)^{k-|W|}G(\bigcup W).
\]
Pair complementary terms. **Every reading is even**, and every reading with $k$ and $m$ of different parity vanishes. For the other parity, $H_\pi/2$ is a signed sum of evaluations $w_S$ at unions of blocks. Those sets have at most as many cyclic changes as $\pi$.

Conversely, for each $m$-set $S$ read

* $S|S^c$ when $m$ is even,
* $I|(S-I)|S^c$ for a nonempty proper subset $I$ of $S$ when $m$ is odd.

Both give $-2w_S$. In the second case only $S$ and $S^c$ contribute to the alternating sum. Use an entire run of $S$ as $I$ if possible, otherwise split the single run in two. At every boundary budget at least three, the accessible integral row lattice is therefore exactly **twice** the lattice of coordinate evaluations at the $m$-sets within budget. A single ordinary union on $S^c$ instead reads $-w_S$ by zero total weight. The extra bit is the price of retaining just full grouped contrasts.

### The sharp all-size boundary

The multilinear polynomial $G$ has degree $m$. Starting a linear pass at an initial zero, its values on words with at most $m$ changes determine it integrally by the [prefix interpolation lemma](folded.md#construction-and-proof). Closing a binary word adds at most one change and gives an even total. Thus $2\lceil m/2\rceil$ cyclic changes suffice for all primitive coordinates. For the reverse direction take the coefficients of
\[
 \prod_{j=0}^{m-1}(x_{2j}-x_{2j+1}).
\]
They are primitive, by cancellation on the unique omitted pair of any possibly nonzero $(m-1)$-marginal. Every supporting set has a change across each of the $m$ designated edges. On the circle the count is even, giving the matching lower bound. This column need not belong to a smaller symmetry sector.

### Integral basis and read count

Over $\mathbb Q$ the primitive dimension is $\binom{2m}m-\binom{2m}{m-1}=C_m$. Indeed, let $U$ add and $D=U^\top$ remove one label. On $j$-sets one has $DU-UD=(2m-2j)I$ by counting, so $U$ is injective at $j=m-1$ by the inner product. The coefficients of $\prod_{(i,j)\in D_0}(x_i-x_j)$ over noncrossing perfect matchings $D_0$ with $i<j$ form an integral basis. Their lexicographically first supporting sets are the opening sites, all distinct because the matching is recovered by the stack rule. Those sets are counted by the balanced parenthesis words, $C_m$ by reflection. The pivot minor is unit triangular. This also proves saturation and that the full grouped lattice has Smith form **$2I_{C_m}$** on the primitive domain. For $m=3$ this concerns the primitive five-dimensional part of the twenty middle coordinates.

The two optima above concern the boundary cap and unrestricted read count. In a restricted matrix, a generating set need not contain a basis subset. The replay checks joint attainment of the optima below by integral elimination.

## An exact test on the reflection-odd boards

Retain the rotation-invariant, reflection-odd sublattice. With the diagram basis, a permutation of the sites introduces a sign for every reversed pair. In each dihedral orbit take the signed sum, once per distinct diagram, using one additional minus for a reflection. A stabilizer with inconsistent signs forces the coefficient to be zero. Otherwise the coefficient at one diagram determines the orbit integrally. Orient the first nonzero coordinate positively. This reconstructs the [historical basis](../../../artifacts/campaign55/oddmotion.json) up to independent signs and reproduces all 24 leading sets.

A cycle partition of any rotation consists of residue classes modulo the number of cycles. Reflection permutes the blocks. Therefore its full hit count is equal to its own negative. The cycle partition of a reflection is stabilized by that reflection as well. This is a statement about invariant groupings, including perfectly legitimate cyclic operations. A reflection acts by a sign on this difference, so one should not automatically interpret its grouping as an equivariant trace with trivial action on the coefficients.

For arbitrary blocks, eliminate the coordinate rows of each boundary class in increasing cost, using only unit pivots. Rotation and reversal allow one representative per dihedral orbit. The inclusion–exclusion formula proves that considering these evaluations suffices even for arbitrarily many groups. The resulting cumulative **integral ranks** are

| Sites | Two changes | Four | Six | Eight | All higher | Minimum readings at full rank |
|---|---:|---:|---:|---:|---:|---:|
| 12 | 0 | 1 | 2 | 2 | 2 | 2 cuts |
| 14 | 0 | 6 | 19 | 22 | 22 | 22 triples |

At budget two the reflection symmetry of a contiguous cut gives zero. The [JSON](../../../artifacts/campaign57_pilot/gln_folded.json) records each chosen partition as a list of masks, site zero in the low bit. Its matrix in `physical.N.columns` is $-H/2$ on the oriented columns. On twelve sites the two partitions have masks $(159,3936)$ and $(303,3792)$. On fourteen sites the first one has $(63,128,16192)$ and the last $(3,2864,13516)$. The [tests](../../../test_composition57_gln_folded.py) compute the determinants directly on hit counts, of absolute values $2^2$ and $2^{22}$. A reading addresses twelve or fourteen physical sites even though only two or three group controls appear.

### Independent replay of the actual witnesses

The [LVI label lists](../../../artifacts/campaign56/physicalodd.json) specify a radius $r$, a one-based start $j$, the center $c\in\{1,2\}$, and a binary word. For stride $h=4r/m$, re-evaluate
\[
 x_i=(2r-1)^2+c+j-1+ih .
\]
For shortcut date $s$ read the parity after $v_2(h)+s$ iterates of $x/2$ on even and $(3x+1)/2$ on odd inputs. For prime marks compare against the primes up through the square-root bound, grouped for trial divisibility. All recorded words, orbit representatives and period lengths agree.

| Sites | Label records | Distinct inputs rechecked for prime marks | Realizations of individual basis columns |
|---|---:|---:|---:|
| 12 | 640 | 960 | 32 |
| 14 | 5,508 | 11,760 | 268 |

Each record supplies every cyclic start once. Use the specified number of records of each orbit on the indicated side and reconstruct the entire signed column. Records in one test are distinct, and different tests can reuse a record. Counts include both centers and all archived lists, including partial bands. They are counts of *stored witnesses* and their replay, with no new claim about first occurrence on a band or independence of the words. Run `python3 -B -m composition.lvii_pilot.gln folded` at repository root.
