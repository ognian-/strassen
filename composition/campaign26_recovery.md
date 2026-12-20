# Paying for a lost knot reading and a hidden address

[XXVI register](campaign26.md) · [Knot program](twentysix/knots.py) · [Knot certificates](../artifacts/campaign26/knots.json) · [Search program](twentysix/search.py) · [Search certificates](../artifacts/campaign26/search.json)

## Four short suffixes

Use the [assessment's conventions and two-probe obstruction](campaign26_knots.md), writing `a,b` for the positive Artin generators and capitals for inverses. The minimum pair **(maximum length, total length) is (4,14)** for a fixed four-probe panel with one disclosed erasure. Count crossings in the suffix before closure. One answer is

$$
 \mathtt{Ab},\quad\mathtt{aBAA},\quad\mathtt{aBBB},\quad\mathtt{ABaa}.
$$

All four actions induce three-cycles. Any triple recovers the integral action of every pure input. The [earlier result](campaign26_knots.md) on recovering the braid with writhe still applies.

Let $K$ be a suffix matrix. The signed reading is $2-\operatorname{tr}(MK)$ and the observation is its absolute value. If $M'=M+2V$ is another pure input, expansion of determinant one modulo four gives $\operatorname{tr}(V)=0\bmod2$. Modulo two the two three-cycles differ by $I$. Thus all signed readings change by the same amount modulo four. They are odd, so equality of absolute readings means either all signs agree or all reverse.

Write $C$ for the three rows $(K_{11},K_{21},K_{12},K_{22})$ and flatten matrices in row order. For each triple, the four signed maximal minors have gcd 16. The primitive kernel matrices in lexicographic triple-index order are
$$
 (1,-1,1,-2),\quad (1,1,1,0),\quad (0,-1,2,1),\quad (2,-3,0,1).
$$
All have odd trace. With equal signs, $V=kL$ for the indicated primitive matrix $L$. For $k\ne0$, the determinant difference divided by $2k$ is $\operatorname{tr}(\operatorname{adj}(M)L)+2k\det L$, odd. With reversed signs $C(M+M')/2$ would be the constant column 2. That integral column would preserve divisibility by 16 of every maximal minor upon adjoining it. Each augmented matrix has a minor equal to 8 or $-8$.

This gives uniqueness. For an explicit inverse try the eight signs. Use a nonsingular three-column minor, solve by Cramer's rule with the other entry as parameter and impose determinant one, a quadratic or linear equation. Retain integral roots giving pure inputs and recheck all readings. The archive checks the inverse on 322 histories per triple and distinctness on 8,746 per triple. The tests concern valid observations.

For the converse enumerate signed words by increasing length through four and retain one shortest word per integral action. Deduplication is exact under every left prefix. Odd trace picks out both knot permutations. There are eight actions of cost two and 44 more of cost four. Repeating an action leaves an erasure with at most two different readings. For distinct actions the 70 panels of cost 8, the 2,464 of cost 10 and the 26,488 of cost 12 all contain a failing triple. The archive stores 1,260 triples with actual collisions covering those panels. This also excludes smaller maximum lengths since a three-cycle has even word length.

At total cost 14 the first screen proves 16 panels, refutes 105,844 and leaves 92 unclassified. At cost 16 the counts are 148, 134,113 and 1,490. **All 1,582 unresolved panels fail.** In a post hoc search enumerate pure matrices of entry magnitudes at most 20, 50 and 100. Solve $ad=1+bc$ for $d$ with $a$ odd, $b,c$ even. The three boxes contain 690, 4,146 and 16,322 matrices, leaving 488, four and zero panels unresolved. For each of 950 additional conflicting triples the archive includes two words. Reduce the odd/even first column by subtracting twice the smaller absolute entry from the larger with the appropriate sign. Parity prevents equality, so the larger magnitude strictly drops. The remaining matrix is an upper shear up to a central sign. Reverse the moves and check the word. Here `x,y` are the pure squares, capitals their inverses and `z` the central full twist. Thus there are exactly **16 optimal panels** and 164 feasible through maximum four, counted as unordered sets of distinct integral actions at their shortest lengths.

## One unknown error

[Post hoc extension](twentysix/reliable.py) · [Proofs, collisions and addresses](../artifacts/campaign26/reliable.json)

For five fixed probes the minimum possible maximum length is **six** and the minimum possible total length is **22**. Both minima hold separately and are achieved together by
$$
 \mathtt{aaab},\quad\mathtt{abAA},\quad\mathtt{Abbb},\quad
 \mathtt{ABaa},\quad\mathtt{AAbbAb}.
$$
One wrong answer, including a plausible odd integer, can be corrected. Equivalently any two disclosed erasures are tolerable. Indeed, the [distance criterion](campaign26_knots.md#4-known-erasures-and-arbitrary-errors) requires and suffices that every triple be injective. For the ten triples the primitive kernels all have odd trace. The maximal minor divisors are $24,12,48,36,24,84,24,48,72,48$. In each case at least one augmented minor violates divisibility. The sign and determinant proof above applies verbatim with these divisors. Try the ten triple decoders, reject invalid inputs and keep the unique action within one mismatch over all five readings. The archive verifies the clean transcripts and 6,440 corruptions across 322 inputs. Uniqueness for unbounded inputs follows from the triple proof.

For the lower bound a repeated probe fails by the two-reading obstruction. Replace every suffix by a shortest representative. Each has even length at least two.

* Through length four any qualifying five would have all five four-subsets among the 164 certified panels above. Extending each by a larger index and checking the other four subsets gives none.
* For total at most 20, if exactly one length exceeds four then the other four cost at least 14. They must be one of the 16 optima and the fifth must have length six. There are 196 new actions of this length. Among $16\cdot196=3,136$ candidates the small history test rules out 3,032. The two height boxes through 20 and 50 leave 40 and zero. The archive supplies the failing triples.
* With two lengths at least six the remaining triple costs at most eight. Each of the 1,288 possible such triples already has a collision on the 322 histories. Three lengths at least six would consume at least 22 in total.

Both bounds concern fixed nonadaptive suffixes and the pure integral action. No crossing charge for the input braid is included.

## Descent and arithmetic

On the ordered Magnus expansion the formal Artin words `aba` and `bab` already disagree at degree one. The pure words `xy` and `yx` first disagree on $XY$. For the pure commutator a change of basing by the first Artin generator reverses that coefficient. Conjugation by `ab` or `aa` preserves it but changes $X^2Y$ from zero to $-1$ or $1$. These substitutions can be checked in the [Work 65 matrices](campaign26_knots.md). Indeed conjugation by `a` fixes $X$ and sends $Y$ to $-Y^{-1}X^{-1}$, and conjugation by `ab` sends $X$ to $Y$ with the same second image. Central factors cancel in the commutator. Equal writhe fixes the central lift here. Its closure determinant is 16. Both signs of stabilization preserve the deleted-row cofactor on six controls, including this word. The [ordered-current return test](campaign26_history.md) keeps the basing visible. The regular $C_2$ flip passes the unit, equivariance, independent translations and two-step hexagon checks on basis elements as in the [historical half-braiding](/home/ogi-agent/poly_complex/poly_complex/theory156-half-braiding-hexagon.md). These tests supply neither a general descent theorem for marked coefficients nor a construction of a chiral algebra.

The [height proof](campaign26_knots.md#5-the-integral-closure-derivative-at-every-size) has two different inputs. Counting paths by reflection gives the determinant valuation. Dividing *individual rows* uses the two-sided turnback projector and the primitive change of basis at the first height hit. Rechecking the latter, every nonidentity pairing reduces the number of open strands at the cut. Before the cut it replaces some openings by closings. After it the deficit decreases without changing sign. This orders the off-diagonal terms strictly below the chosen path. The identity coefficient one gives a triangular unit minor even after reduction. Differentiating the inserted projector costs no extra term on a difference column since the zeroth Gram matrix is constant. The general existence input and the quoted determinant identity remain as in the assessment.

As an independent local test [eliminate the turnback equations](twentysix/projectors.py) directly over $(\mathbb Z/p^3)[s]/(s^2)$ at $\delta=1+s$. Fix the coefficient of the identity to one. Pivot on units on the constant system, solve the derivative equation with the extra loop coefficients moved to the right, and substitute into **all** equations. At $(h,p)=(5,2),(8,3)$ the totals are 113 and 6,007 equations. The trace has constant zero and derivative $4\bmod8$ and $6\bmod27$, respectively. This tests two exceptional heights without using a rational recursion through a pole. The archive also repeats the height counts through 44, the half-form ranks through eight and integer determinants through six. The [independent Smith checks](../artifacts/campaign26/planar_sage.txt) remain available.

For six pairs use the first weight-20 relation in the assessment, assigning its first ten vertices in sorted order to distinct owners and the last ten as destinations. Minimize total unit edge moves with a free bijection between owners and destinations, no congestion and no sharing of moves. Subset assignment on the exact component distances gives the following results. Counts are of optimal assignments. One shortest route per owner is saved.

| Allowed edges | Cost | Assignments | Dimension of edge span $d$ | Rank $r$ of $D/2$ mod 2 | Two-copy rank $r^2$ of $d^2$ |
|---|---:|---:|---:|---:|---:|
| Shared | 34 | 72 | 131 | 121 | 14,641 of 17,161 |
| Rotation only | unreachable | 0 | 100 | 100 | 10,000 of 10,000 |
| Temperley–Lieb only | 20 | 10 | 131 | 121 | 14,641 of 17,161 |

Take the incidence differences on an actual spanning forest as the input basis. In the rotation-only graph some components meet the support only once, including at vertex 3. Thus this binary relation cannot lie in its edge span. On the full tensor square permit each site to append linear readings of its own input, then tensor the two local encoders. Each must be injective because a lost nonzero vector kills an entire simple tensor. Rank forces $d-r$ extra binary readings **per site**, attained by the recorded coordinate extensions and inverse matrices. For the unscaled derivative every entry is even, giving rank zero modulo two. Dividing by two here normalizes an even form. A second Taylor coefficient and a second derivative also differ by $2!$. This experiment prices added linear readings on a restricted input, with no transfer of the direction-wire cost model.

## Search transfer

Fix one graph, observed coordinates and target set. For a coordinate $u$ use the largest ceiling of its positive decrease divided by the actual edge cost as $L$. Discard coordinates decreasing on a free edge and those with no decrease. Then
$$
 \max(0,\lceil(u(v)-\max_{g\in G}u(g))/L\rceil)
$$
is consistent in the directed graph. Use zero, the first coordinate, or the maximum over the retained panel. Continue through every queue key at most the optimum and store every equal predecessor, even on free edges. The comparison checks the literal sorted lists of shortest words. Timings for constructing the graph, normalization, target evaluation and search are [separate](../artifacts/campaign26/search-seconds.json). Tables count vertices, edges, reading cells, peak queue and reached vertices. No wall-time saving is inferred from expansions alone.

| Physical task | Tasks | Shortest witnesses | Zero pops | First pops | Full pops |
|---|---:|---:|---:|---:|---:|
| Signed exchange through depth 2 | 1 | 16 | 19 | 19 | 19 |
| Through depth 3 | 1 | 48 | 65 | 65 | 65 |
| Through depth 6, each of two placements | 1 each | 656 each | 2,018 | 2,018 | 2,018 |
| Rotations, values | 3,152 | 4,336 | 35,718 | 34,970 | 30,772 |
| Rotations, ancestry | 3,152 | 4,322 | 36,218 | 35,050 | 28,996 |

Exchange uses all four signed shears, the 18 physical ranks and the first layer where the two sums differ. This is a retrospective benchmark including the cost of constructing that layer. Rotations use the frozen XXV programs, every ordered pair of visits one to four corners apart, and a directed charge of one per newly demanded item. The observation records missing items. Unrolling a single turn eliminates free cycles. The separate [all-tree optimization](campaign26_geometry.md) does not train this test.

In reverse, charge one plus the distance from vertex zero in the shared graph per closure probe. Before solving paths, cover each pair of vertices by a coordinate attaining the full normalized bound. Greedy uncovered-pairs per price followed by deletion gives 86 probes costing 483 for shared edges, 97 costing 577 for rotations alone and 86 costing 483 for TL alone. All 132 cost 926. Every pair retains its full bound, hence all queue decisions for a fixed tie rule. The 36,802 pilot distances are replayed. The greedy prices are the baseline for the exact optimization below.

### Exact travel price and an all-size reduction

[Post hoc cover solver](twentysix/probes.py) · [Panels and dual weights](../artifacts/campaign26/probes.json) · [Independent checks](../test_composition26.py)

Take all $\binom{132}{2}=8,646$ unordered pairs, including pairs in different components. The objective here is to preserve **every full-panel lower bound**. Preserving just a specific set of shortest paths could be cheaper. For each pair require one probe attaining the maximum. Remove duplicate sets of maximizers and strict supersets. The entire problem reduces to compulsory single probes and a weighted vertex cover.

| Graph used to normalize the readings | Compulsory | Remaining pairs | Fewest probes | Minimum bill | Probes at that bill |
|---|---:|---:|---:|---:|---:|
| Shared | 0 | 914 | 66 | 413 | 66 |
| Rotation only | 90 | 10 | 97 | 577 | 97 |
| Temperley–Lieb only | 0 | 914 | 66 | 413 | 66 |
| One panel for all three | 90 | 52 | 111 | 684 | 111 |

The remaining pairs always join vertices with opposite loop parity against matching zero. Route flow from the source through one side, then across these pairs to the other side, then to the sink. Charge each vertex its price and give the middle edges more capacity than the full bill. A minimum cut selects the source-side vertices left unreachable and the opposite vertices reached. The archive gives **equal** feasible bills and dual weights. On each pair or singleton pay a nonnegative amount so that the sum incident to any probe never exceeds its price. Summing these amounts proves a lower bound for any cover. This also gives exact protection against $e$ lost readings when repetitions are allowed and independently charged. Repeat the optimal panel $e+1$ times. Conversely each obligation must have at least $e+1$ occurrences, multiplying the dual bound by the same factor.

**Why 914?** For any $n\ge2$ consider the *unscaled* loop readings of noncrossing perfect matchings on $2n$ labelled points. This includes the first and third rows of the table, where every normalization constant is one. Define $d(A,B)=n-\ell(A,B)$. A panel preserves the maximum absolute difference over all readings on every pair **if and only if** it covers the graph joining matchings whose union is one loop. For every even $n$ the least number of probes is **exactly $C_n/2$**, with $C_n$ the Catalan number.

Each matching bijects odd to even boundary points. Alternating loops are cycles of the relative permutation. Hence $d$ is transposition distance, since splitting each cycle takes length minus one transpositions and a transposition changes cycle count by one. The full maximum is $d(A,B)$ by the triangle inequality and evaluation at $A$. At the diameter $n-1$ only $A$ and $B$ attain it, as equality requires one reading of $n$ and one of one.

For a pair below diameter, draw the chords of $B$ in a disk. Their complementary regions have connected dual graph with the chords as edges. Color those edges by the loops of $A$ with $B$. As long as two colors remain, two differently colored edges share a region. Reconnect their endpoints by the other noncrossing pairing inside that region. This is possible by following the two boundary intervals between the chords just inside the region. It switches two partners of $B$, joining the two loops. Repeat to obtain $C$ at distance $n-1$ from $A$. The number of switches is $n-1-d(A,B)$ and the triangle inequality forces $d(B,C)$ to equal that number. Thus both $A$ and $C$ attain the maximum on the original pair. Covering the diameter edge $\{A,C\}$ suffices. The resulting diameter edge counts for $n=2,\ldots,7$ are $1,4,21,131,914,6910$.

For a lower bound rotate each matching by one boundary point. This always gives a diameter partner. To see it, label an adjacent chord $1,2$ and let $j$ be the partner of $2n$. The rotated copy contains $2,3$ and $1,j+1$. Suppress the segment $j+1,1,2,3$ to a single rotated edge after deleting points 1 and 2. This gives exactly the smaller matching and its one-step rotation. Induction from one chord proves the claim. Rotation is bijective, so each matching occurs twice in the list of ordered pairs. A cover needs at least half the matchings. For even $n$ a diameter switches permutation sign. Either sign class is a cover and rotation pairs the classes bijectively. This proves sharpness. For odd $n$ the reduction still applies, but this parity construction no longer gives a cover.

## Address, error model and deadline

Use [the six failed public blocks](campaign26_search.md#three-transfers-tested-before-scheduling-xxvi), including repeated histories in every eligible block. Encode a partition of the six group names in a trusted fixed-width field. Charge $\lceil\log_2 k\rceil$ for $k$ names and one per retained raw bit. Only raw bits can be erased or flipped. The decoder next learns the OR edit, possibly empty, and price cell. Its output must be a member of the full optimum intersection.

Enumerate all 203 group partitions and 512 raw panels. Of the 33 minimal obstructions on the union of possible masks, only those entirely in the current group class matter. Reject a panel exactly when some such obstruction can share a received transcript. This uses all members of each obstruction, including for errors. Replay every winning received class through each of the ten edits and 25 prices. With full group information the original ten triples and pilot thresholds are retained.

| Raw channel | Group hidden | Best paid total | All six names paid |
|---|---:|---:|---:|
| Exact | 2 | 2 | 4 |
| One erasure | 4 | 4 | 5 |
| One flipped bit or none | impossible | 6 | 7 |

For errors one optimal partition groups the first five blocks and singles out the sixth. The five raw bits have mask 115. Thus a single trusted bit can restore feasibility even when all nine raw coordinates alone fail. After an edit the state is precisely the set of possible successor masks. All answers are checked on that set. Repeated undisclosed edits require the separate controller analysis.
