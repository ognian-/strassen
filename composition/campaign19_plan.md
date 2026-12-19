# Campaign XIX assessment · Associahedra, chiral operations and the price of an order

19 December 2026 · [Four original representations](campaign17_plan.md) · [XVIII](campaign18.md#j-smaller-trades-and-the-dimension-of-comparisons) · [Pilot](chiral_pilot.py) · [Evidence](../artifacts/campaign19/chiral_pilot.json) · [Tests](../test_chiral_pilot.py)

**I recommend a fifth line on what survives when several operations are combined.** Use planar trees to specify the order of combination. Use Beilinson–Drinfeld chiral algebras to distinguish ordinary multiplication, the singular coefficient of a collision and the information kept at intermediate steps. Give each proposed measurement a concrete task.

* **Jones scheduling.** Simple-pole coefficients recover every order-price difference over the integers. An existing pair of batches needs fourteen distinct insertions if each measurement reports a single summed coefficient. Resolving the same coefficients by support makes an exact sparse representation practical on all eighteen archived planning cases.
* **Walsh sharing.** Three fixed parity bits detect all 606 single rotations that change either archived eight-leaf cost. Two cannot suffice. The same three bits flag 551 ties as well. Even the full depth parity loses the cost on some pairs of trees.
* **The historical defect.** Two coefficient probes give the missing Koszul vector of the labelled hexagon. The old map from graph cycles still has zero image there.

These are results of the assessment. The [proposed experiments](#6-additions-to-campaign-xix) remain open.

## 1. What to carry forward from poly_complex

I used the [source register](../poly_complex_sources.md) for the numbered Theories and the local companion checkout for the Works. The links pin both versions. All three of the following comparisons matter for the new experiments.

| Earlier result | Consequence here |
|---|---|
| [Theory 62 §§2–3][t62] identifies rotations with flips and gives Catalan convolution with the same result under every bracketing. [Theory 63 §§2–3][t63] proves the incidence correspondence in all arities and describes grafting in a fixed slot. | A tree on $d$ ordered leaves is a triangulation of a rooted $(d+1)$-gon. Every proper internal interval $[i,j)$ gives diagonal $(i,j)$. Fixing one diagonal gives the product of the inner and outer rotation graphs. A flip across that diagonal leaves the product. |
| [Work 69 §§1–3][w69] uses the hexagon with weights $(1,a,b,1,1,1)$. It has 14 vertices, 21 flips, three squares and six pentagons. Its eight independent graph cycles have image ranks 8, 3 and 0 in the occurrence, compressed and minimal presentations. [Theory 48 §13][t48] explains the zero. | As [Work 53 §3][w53] showed, the nine face boundaries generate the full integral cycle lattice with one primitive relation. A vertex value can vary substantially even when the sum of its differences on every closed path vanishes. Look for actual coefficient labels when a target is a syzygy. |
| [Work 70][w70] and [Work 96 §3][w96] retain the marked edge and insertion site. The pentagon at site 2 lands on a hexagon facet with five vertices, five edges and one face. [Work 71 §1][w71] distinguishes 14 cyclic planar trees from all 105 labelled trivalent trees on six leaves. | Check grafting for the chosen operation. Preservation of the earlier potential under ear insertion does not imply preservation of a bracket. Keep the planar experiment separate from an unordered shape census. |

There is already a common data set. [Campaign VII](campaign7_walsh.md#rotations-distances-and-gamma-angles) priced all 429 ordered eight-leaf trees. Exactly 42 of the 1,287 flips preserve the labelled distance matrix, and every flip changes the split polynomial. Section 5 uses those same vertices and prices. The [Catalan transport argument in Theory 208 §1][t208] gives a useful additional check. Connectivity computes a rank on the tree side. A map into the receiving calculation still needs proof.

## 2. Four representations and a chiral operation

Fix a finite batch $X$ of supplied tuples and put $B=\mathbb C^X$ with pointwise product. Write $Q_i$ for a signed Jones residual, $b_i=[Q_i\ne0]$ and $\langle f\rangle$ for a sum over the batch including multiplicities. Apply this last linear map **after** multiplying at each tuple. Define
$$
 M(S)=\left\langle\prod_{i\in S} b_i\right\rangle,
 \qquad W(A)=\left\langle\prod_{i\in A}(1-2b_i)\right\rangle.
$$

| Representation | Measurement on labelled slots |
|---|---|
| Union and inclusion–exclusion | The survivor count is $\langle\prod_{i\in S}(1-b_i)\rangle=\sum_{A\subseteq S}(-1)^{\lvert A\rvert}M(A)$. Subtract from the batch size for the union. |
| Walsh–Hadamard | The same count is $2^{-\lvert S\rvert}\sum_{A\subseteq S}W(A)$. |
| Marked Pascal simplex | For $d=\lvert S\rvert$, the square-free coefficient on $S$ in $\langle(\sum_i y_i b_i)^d\rangle$ is $d!M(S)$. Keep integer multiplicities before dividing. |
| Signed Jones residuals | $\sum_i Q_i^2$ detects a common zero over the supplied integers. Retaining individual $Q_i$ allows the separate failure tests. Powers of the norm alone lose these labels. |

For a precise chiral realization take the affine line with coordinate $z$. The constant commutative differential algebra $\mathcal O\otimes B$ gives the commutative chiral algebra with underlying right differential module $\omega\otimes B$. Its Lie-star bracket vanishes. The constant fields have regular products, and the chiral operation on an input with an allowed pole can still encode multiplication. Distinct slots may have the same test label. Identifying insertion points, forgetting labels and using $b_i^2=b_i$ are three separate operations. See [Beilinson–Drinfeld §§3.3.2–3.3.3][bdcom].

For an operation that detects order, use the **universal level-zero affine currents** of a finite matrix Lie algebra, with the commutator bracket. Take a direct sum over records to multiply coefficients pointwise. Here a record can distinguish different charged nodes at the same tuple. In the coordinate $z$ the singular part of the operator product expansion is
$$
 J_A(z)J_B(w)\sim\frac{J_{[A,B]}(w)}{z-w}.
$$
The double pole has zero coefficient at this level. Use the universal algebra so the currents survive. This is the current construction of [Beilinson–Drinfeld §3.7][bdenv] in the local notation of [Joyce, Example 3.10, (3.15)][joyce]. Equivalently one can embed each $r$ by $r$ matrix into $\mathfrak{sl}_{r+1}$ by adjoining the block $-\operatorname{tr} A$.

At each internal node take the simple-pole coefficient, from the leaves toward the root. Read the resulting current label by a specified linear functional. This calculation uses the zeroth products of currents. An ordinary ordered product of matrices will separately verify the execution price. A scalar readout need not be a homomorphism of chiral algebras. [The factorization theorem, §3.4.9][bdfact], concerns compatible objects on configuration spaces, with external products on disjoint loci and identifications along diagonals. Checking finitely many pentagons alone cannot establish those data or any analytic monodromy. [Work 71 §5][w71] already found that restriction to one real chamber lost a nontrivial global action.

## 3. Exact recovery of Jones order prices

Use the graph and stopping rule of [XVIII](campaign18.md#exact-dimension-on-a-realized-family). A record consists of a tuple with failure set $F$, a charged node with nonempty consumer set $U$, and a price $c$ including multiplicity. For unit charges take one record per test with $U=\{i\}$. Put $T=F\cup U$, $u_i=[i\in U]$, $t_i=[i\in T]$ and
$$
 L_i=\begin{pmatrix}1-t_i&u_i\\0&1\end{pmatrix},
 \qquad N=E_{12}.
$$
Here $1-t_i=(1-b_i)(1-u_i)$. A node is paid once if the first test in $T$ belongs to $U$. This includes the case where that test fails. Outside $T$ the matrix is the identity. Inside $T$ it absorbs every later factor on its right. Thus the upper-right entry of $L_{\pi_1}\cdots L_{\pi_m}$ is exactly the indicator of payment. Take the sum of those entries weighted by $c$.

### What the simple poles measure

For $i,j\in T$, $[L_i,L_j]=(u_i-u_j)N$. The bracket vanishes if either label lies outside $T$. Since $[N,L_k]=t_k N$, start with $i,j$ and append each remaining label in $D$ on the right, in any order. Summing the upper-right entries as above gives
$$
 C_{D;i,j}=\sum_{T\supseteq D}(a_{T,i}-a_{T,j}),
 \qquad a_{T,i}=\sum_{F\cup U=T} c\,[i\in U].
$$
The last sum runs over records. This is a linear combination of charged intersections, since one record gives $c(u_i-u_j)[D\setminus U\subseteq F]$. Every nonzero summand uses at most $|D|-1$ failure indicators. For unit tests this reduces to
$$
 C_{D;i,j}=M(D\setminus\{i\})-M(D\setminus\{j\}).
$$
This explains the shift by one between the number of fields and the intersection degree. The Walsh and marked Pascal formulas of §2 can compute the two intersections. Charges that depend on arithmetic widths require additional weights.

**Inversion.** For a prefix with label set $S$ disjoint from $i,j$, compare orders $S,i,j$ and $S,j,i$ with identical prefix order and identical suffix. A record contributes only if $T$ contains both labels and misses $S$. Inclusion–exclusion gives the price of the first order minus the second,
$$
 \Delta_{ij}(S)=\sum_{K\subseteq S}(-1)^{|K|}C_{K\cup\{i,j\};i,j}.
$$
The transform is its own inverse. Adjacent swaps connect all orders. Equivalently, upper Möbius inversion gives
$$
 a_{T,i}-a_{T,j}=\sum_{D\supseteq T}(-1)^{|D|-|T|}C_{D;i,j}.
$$

Within each support retain only differences between consecutive members in increasing label order. Telescoping supplies every pair. The two transforms and their inverses are integral. The scalar coefficients therefore give exactly the same comparison lattice as XVIII, of unrestricted rank
$\sum_{D\ne\varnothing}(|D|-1)=m2^{m-1}-2^m+1$, or **98,305** for fourteen labels. The realized width rank 89,088 and calibrated bounds 88,616 through 89,088 on the specified family carry over unchanged. There is no corresponding dimension lower bound here for finding just one optimum.

### One collision calculation for a specified swap

There is a direct chiral version of inclusion–exclusion here. On the span of $N$ in each record use the two right bracket operations
$$
 P_k(X)=[X,L_k],\qquad \bar P_k(X)=[X,E_{22}-L_k].
$$
They multiply $X$ by $t_k$ and $1-t_k$ respectively. All these operations commute on this subspace and are idempotent, with $P_k+\bar P_k=1$ and $P_k\bar P_k=0$. They give three choices of measurement starting from the same $[L_i,L_j]$.

* Append $P_k$ for every other member of $D$ to obtain $C_{D;i,j}$.
* Append $\bar P_k$ for the prefix $S$ to obtain the swap price $\Delta_{ij}(S)$ directly. Expanding the product of complementary projections is exactly the alternating sum above.
* For a specified $T$ containing $i,j$, use $P_k$ on the other members of $T$ and $\bar P_k$ on its complement. Only records with this exact support survive. The resulting coefficient is $a_{T,i}-a_{T,j}$.

For example, on a tuple failing only test 5, a unit node used only by 11 contributes $-1$ to the price of placing 5 before 11 compared with the reverse. If a third test also fails and has already run, the corresponding complementary projection kills that contribution. The [direct matrix check](chiral_pilot.py) verifies both forms of the swap and the exact-support formula on four tests.

### A sharp distinction on actual tuples

Use the [two 552,339-row populations](../artifacts/campaign18/schedules.json) with their stored multiplicities. Subtract B from A. For both unit and memoized node charges the pilot checks every support. All contrasts vanish on every proper support. Start with tests 5 and 11 and then append the twelve toggles.

| Price | First distinguishing arity | Full contrast A minus B | Excess for the best common order in XVIII |
|---|---:|---:|---:|
| Unit tests | 14 | −2 | 1 |
| Memoized nodes | 14 | −31 | 12 |

The same signed differences follow by directly swapping the last two tests after the twelve toggles. The best individual orders disagree. Section 4 shows that changing the tree cannot rescue any smaller scalar bracket. This lower bound concerns summed simple-pole readouts with the prescribed test currents. If the support $T$ is supplied, even a two-field bracket in that block reads $a_{T,i}-a_{T,j}$. The support has already recorded the other tests.

### Storage control

Rebuild the nine 48-row batches under width and calibrated charges. For a record of price $c$ add $c(u_i-u_j)$ at every adjacent pair of $T$, directly into a sparse table. Send sorted 32-bit positions, a sentinel and signed 32-bit values using the [XVIII codec](eighteen/comparisons.py). For a price in absolute units also send the descending-order cost $\sum_T a_{T,\max T}$. Each representation below excludes its reference cost and working arrays.

| Comparison coordinates across 18 cases | Bytes |
|---|---:|
| Dense | 7,077,960 |
| XVII prefix differences, sparse as in XVIII | 10,959,496 |
| Summed nested coefficients $C$, sparse | 8,205,728 |
| XVIII support entries relative to the greatest label, sparse | 161,232 |
| Adjacent differences within each support, sparse | **154,368** |

For decoding, telescope within each support with the largest entry set to zero. A test $i$ after prefix $S$ receives the sum of its centred entries over $T$ disjoint from $S$. A subset sum transform gives the transition table. All eighteen replays recovered the exact price, lexicographically first optimum and tie count. Independently inverting the summed coefficients reproduces the same centred table after centring again on each smaller support.

Most savings come from keeping the support explicit. Adjacent differences save a further 4.26% over the sparse greatest-label control. The direct encoder visits only supplied records and their labels. The decoder still expands dense arrays. No timing or memory advantage for the complete solver follows from packet sizes alone.

## 4. Which bracketings survive a rotation or a graft?

Fix $d\ge2$ distinct labels in a fixed order. The ordinary matrix product is independent of the tree. For the iterated simple poles, every nonleaf bracket lies in the span of $N$ in each record. Two nonleaf children kill the result because $[N,N]=0$. The only trees capable of producing a nonzero result are **combs**, with a singleton attached at every step above the deepest pair.

Number the leaves from zero. A comb whose deepest pair starts at position $r$ evaluates to $(-1)^r C_{D;i_r,i_{r+1}}$. Each left attachment reverses the sign. Interleaving the $r$ left attachments with the $d-2-r$ right ones gives exactly $\binom{d-2}{r}$ such trees. Thus the marked Pascal row counts the occurrences of each independent contrast. There are $2^{d-2}$ combs among $\mathrm{Cat}_{d-1}$ trees. At fourteen leaves this is 4,096 of 742,900. The coefficient may still vanish for particular data.

For example, walk once round the four-leaf pentagon. Write $C_{ab}$ for the contrast on the full support with deepest pair $a,b$.

| Tree in cyclic order | $(((ab)c)d)$ | $((a(bc))d)$ | $(a((bc)d))$ | $(a(b(cd)))$ | $((ab)(cd))$ |
|---|---:|---:|---:|---:|---:|
| Simple-pole value | $C_{ab}$ | $-C_{bc}$ | $-C_{bc}$ | $C_{cd}$ | $0$ |

Changing the outside attachment order in the middle two trees preserves the value. The balanced tree drops both brackets. Summing successive changes, including the return to the first tree, gives zero for every choice of the three contrasts.

This also gives an integral statement about the **formal** values, before evaluating any batch. Assign a comb the vector $(-1)^r(e_r-e_{r+1})$ and every other tree zero. For $d\ge4$ there is a zero vertex and every adjacent generator occurs. Paths from that vertex express every generator as a sum of flip differences, by connectivity. Hence the edge differences span the whole sum-zero lattice of rank $d-1$. At three leaves a single edge gives rank one, and at two leaves there is no edge. Closed paths always sum to zero. At the historical hexagon eight combs and six zero vertices give four independent contrasts, despite zero sums around all nine faces.

Exactly $(d-2)2^{d-3}$ edges change the formal value for $d\ge3$. At the innermost rotation each comb meets a comb with a different pair, giving $2^{d-3}$ edges. At each of the $d-3$ higher positions the two successive attachments are on the same side in half the combs. Rotating then gives a noncomb, counted once. Opposite sides interchange without changing the deepest pair. Edges between two noncombs contribute nothing.

**Grafting rule.** For inner and outer trees with at least two leaves, a graft is a comb precisely when both trees are combs and the insertion replaces one of the two deepest outer leaves. Otherwise a vertex has two nonsingleton children. Replacing $c$ in $((a,b),c)$ by a pair kills the bracket. Replacing $a$ preserves a comb. A fixed diagonal still defines an induced product of rotation graphs in both cases.

| Leaves | Trees | Flips | Squares | Pentagons | Combs | Flips changing the formal value |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 5 | 5 | 0 | 1 | 4 | 4 |
| 5 | 14 | 21 | 3 | 6 | 8 | 12 |
| 8 | 429 | 1,287 | 990 | 495 | 64 | 192 |

The pilot independently compares rotation neighbours with one-diagonal replacements for 625 trees and 1,728 edges on two through eight leaves. It checks all 77 proper diagonal choices across these sizes. Counting every slot and every pair of nontrivial factors gives 3,456 grafts, of which 642 are combs. To separate the formal values numerically, the test uses one all-present block with upper-right entries $2^i$. This is a linear combination of singleton-owner blocks with the same full support.

### The old coefficient gap

In [Work 69][w69] set $u=a-1$, $v=b-1$. Allow polynomial coefficients by scalar extension and put
$$
 H(u,v)=\begin{pmatrix}u&v\\0&0\end{pmatrix}.
$$
The simple pole for $H(u,v)$ and $H(s,t)$ has label $(ut-vs)N$. Reading its upper-right entry against the two probes $E_{11},E_{12}$ in that order gives $(-v,u)$. Multiplying by $(u,v)$ gives zero. This realizes exactly the minimal Koszul relation and its orientation in [Theory 48 §13][t48]. The extra polynomial labels supply the coefficient data. This does not lift a historical graph cycle to the missing generator.

## 5. A different current for Walsh trees

The Jones bracket is a poor predictor of sharing. On all 192 flips changing its formal vector, the **optimized Walsh cost stays equal**. It misses every one of the 374 changes in that cost. It also agrees on the 42 endpoint rotations preserving all labelled distances. These are the trees $(0,(B,7))$ and $((0,B),7)$, which either share the same deepest pair or both vanish.

To retain internal groups take matrix units with coefficients in the algebra of functions of a binary vector $x$. Write $\chi_S(x)=(-1)^{|S\cap x|}$. Give leaf $i$ the label $\chi_{\{i\}}E_{i,i+1}$. On consecutive intervals,
$$
 [\chi_{[i,k)} E_{i,k},\chi_{[k,j)} E_{k,j}]
 =\chi_{[i,j)}E_{i,j}.
$$
The reverse matrix product vanishes. The final pole is the same on every tree. Recording the intermediate coefficients recovers exactly the clade masks used by [the Walsh planner](parsimony.py), including balanced subtrees. Keeping their multiplicities also gives the split polynomial by multiplying $1+y\chi_S$ over proper clades, using the complement convention of VII. Legal moves still require that the clade have uniform state.

### A smaller observation with an exact one-edge guarantee

Multiply the characters of all proper clades, including leaves. The result is a single character whose mask $h$ is the XOR of those clades. Equivalently $h_i$ is leaf depth modulo two. For a fixed even-weight probe $q$ send the bit $q\cdot h$ over $\mathbb F_2$. Even weight makes the bit independent of complement. A rotation on consecutive nonempty blocks $A,B,C$ replaces $A\cup B$ with $B\cup C$, changing $h$ by $A\cup C$. The bit can therefore be updated from the two outer blocks.

**Task.** Given two trees known to differ by one flip, demand that their messages differ whenever the chosen price changes. Allow a false alarm on a tie. Use the fixed placement and the optimized placement from VII. Probe integers are binary masks with leaf zero in the low bit.

| Required change | Required flips | Minimum bits | One set of probes | Flips flagged |
|---|---:|---:|---|---:|
| Fixed price | 320 | 2 | 195, 216 | 1,170 |
| Optimized price | 374 | 3 | 129, 90, 108 | 1,157 |
| Either price | 606 | 3 | 129, 90, 108 | 1,157 |
| Every rotation | 1,287 | 5 | 132, 10, 144, 34, 192 | 1,287 |

For the third row the XOR differences of every pair from $\{0,2,4,9,19\}$ occur among required flips, with masks taken modulo complement. A linear message must distinguish all five masks, so two bits are impossible. The masks in the lower bound need not be tree values. The proof uses linearity on their differences. The [certificate](../artifacts/campaign19/chiral_pilot.json) checks such witnesses of sizes 3, 5, 5 and 17 respectively, and verifies all upper witnesses on every edge.

**All arities.** For $r$ even probes form a vector of prefix parities $P_i\in\mathbb F_2^r$ at each boundary $0\le i\le d$, with $P_0=P_d=0$. Every quadruple $i<j<k<l$ occurs as the endpoints of three consecutive blocks in some rotation. Its change is $P_i+P_j+P_k+P_l$. Thus detecting every rotation amounts to forbidding zero sums on four distinct boundary positions. A repeated value can occur at most three times and only one value can repeat. The remaining distinct values have distinct unordered pair sums of different elements. Conversely, given $d-1$ elements with that property, translate one to zero, use zero three times including the two ends, and use each other value once. Successive prefix differences define even probes that detect all flips. This proves an exact reduction for $d\ge3$ to a binary Sidon set, with necessary bound
$$
 \binom{d-1}{2}\le 2^r-1.
$$
For eight leaves the bound alone forces five bits.

**Limits.** The three-bit message for either cost certifies 130 of the 681 ties on an edge. On arbitrary pairs even full depth parity modulo complement gives just 85 classes and 758 unordered within-class pairs with different costs. Trees 2 and 11 in the zero-based VII order have the same mask 5 and fixed prices 15 and 16. The experiment is about adjacent changes. It does not transmit a winning placement or a move tree.

## 6. Additions to Campaign XIX

Keep the [four groups of experiments already proposed in XVIII](campaign18.md#recommended-next-experiments). Add the following in priority order.

1. **Jones and arriving unions.** Benchmark the direct support encoder against the sparse greatest-label control, the XVIII prefix representation and greedy planning. Measure acquisition, updates, peak storage, decoding, ties and break-even reuse on held-out batches. Check exact linear ranks on new failure masks. For unions, share a record only when the lifted state, consumer set and stopping semantics agree. Test on a deletion or arrival that changes the first consumer.
2. **Ordered Walsh transfer.** On sixteen leaves test interval updates and the prefix criterion before pricing larger families. Compare the number of skipped optimizations at fixed bit counts, hold out placements and retain a full exact check for every claimed tie. Separately test recovery of a winning move tree against XVIII’s existing measurements. A detector with many false alarms may have no runtime value.
3. **Chiral operations and grafting.** Keep the constant commutative object as a control. Compare summed and support-resolved residues under repeated labels, changed insertion slots and permutations. Check the two orders of disjoint contractions and the three-term Jacobi relation at overlapping collisions. Price any intermediate labels. Carry a construction into the compiler only if it preserves the actual ordered outputs and recomputed costs.
4. **Other recurring lines.** For direction records, test the fixed-diagonal product rule only on compositions with an explicit split of retained labels. For Fox H, first exhibit a specified operation on its modes and prove it preserves the observation being compared. A merger of tensor sites, an analytic pole of a Mellin kernel and a collision on a curve have different inputs. The existing RDIC, Fox H, matrix and arithmetic targets remain in scope independently.

## Reproduction

Run at repository root with the archived campaigns through XVIII. The pilot has no live dependency on the companion repository. The descent regression follows XVIII’s SageMath instructions.

```bash
python -B -m composition.chiral_pilot > /tmp/chiral_pilot.json
cmp /tmp/chiral_pilot.json artifacts/campaign19/chiral_pilot.json
python -B -m unittest -v test_chiral_pilot test_composition18 test_schedule_pilot
```

The tests also use direct stopping on all four-test permutations, unrestricted coordinate vectors through five tests, explicit matrix commutators, raw clade changes and independent interval masks. These are checks on the finite coefficients and proofs above. The implementation uses the established current algebra construction and does not implement a general system for differential modules.

[t48]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-48.md
[t62]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-62.md
[t63]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-63.md
[t208]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-208.md
[w53]: https://github.com/ognian-/poly_complex/blob/a06cdf89ddd4526251a034eedc9ba3c3e2e5bf5e/work-53.md
[w69]: https://github.com/ognian-/poly_complex/blob/a06cdf89ddd4526251a034eedc9ba3c3e2e5bf5e/work-69.md
[w70]: https://github.com/ognian-/poly_complex/blob/a06cdf89ddd4526251a034eedc9ba3c3e2e5bf5e/work-70.md
[w71]: https://github.com/ognian-/poly_complex/blob/a06cdf89ddd4526251a034eedc9ba3c3e2e5bf5e/work-71.md
[w96]: https://github.com/ognian-/poly_complex/blob/a06cdf89ddd4526251a034eedc9ba3c3e2e5bf5e/work-96.md
[bdcom]: https://math.uchicago.edu/~drinfeld/langlands/chiral/cha_ch3.pdf#page=9
[bdfact]: https://math.uchicago.edu/~drinfeld/langlands/chiral/cha_ch3.pdf#page=24
[bdenv]: https://math.uchicago.edu/~drinfeld/langlands/chiral/cha_ch3.pdf#page=57
[joyce]: https://people.maths.ox.ac.uk/joyce/VertexAlgebras2021/VA3%2B4.pdf#page=18
