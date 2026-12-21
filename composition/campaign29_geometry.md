# Two resets and weighted Pascal loops

[Campaign XXIX](campaign29.md) · [Piecewise proposal and poly_complex references](campaign29_piecewise.md) · [Homogeneous coordinates](pascal_projective.md) · [Tests](../test_composition29.py)

## When can two histories share a state?

Use the pilot's labelled observation $K=(S,A_0,A_1,A_2)$, its predicates and fee 65. In the physical model carry the triple identifier. In the sorted-role model retain the sorted action labels with the same $K$. Two resets are initially available. A continuing yes consumes one. A forced question is legal if ordinary completion still fits on both replies. The controller must also be able to choose an ordinary question whenever the external operator stops intervening. State counts distinguish public observations. There is no separate external balance register.

[Construction](twentynine/rdic.py) · [Splits, budgets and witnesses](../artifacts/campaign29/rdic.json)

| Observation | Public keys | Keys with credit kept separately | Additional states from grouping whole credit levels | Necessary and sufficient extra states | Total |
|---|---:|---:|---:|---:|---:|
| Physical | 55,256 | 79,292 | 107 | 106 | **55,362** |
| Sorted roles | 44,652 | 63,940 | 86 | 84 | **44,736** |

Here is how to recover the tables. Starting from each root, store a bit at position $a$ of word $r$ when that balance and credit are attained. For a question costing $c$ with minimum admissible budget $t_r$, keep positions at least $t_r$, shift down by $c$, and move that word down one credit on a continuing yes. Stop on a common action. This gives 222,242 and 161,419 triples of observation, credit and balance. Restricting $S$ makes the graph acyclic.

**Lower bound.** Order histories by credit $r<s$ with balances $a,b$. Write $f_r$ for the ordinary optimum. The two histories cannot share an ordinary policy if $b<f_r(K)$. Any policy legal with fewer credits costs at least $f_r(K)$, and the same answers remain possible. Otherwise the cheaper-credit policy fits both. A second reason to separate is a question legal in both histories with a common reply leading to a previously separated pair. Propagate this test from small supports upwards. Each recorded witness forces an additional state at that observation, independently of other observations. Ten observations in each model need the second reason alone.

For example, on physical triple 571 the histories have credit and balance $(0,23),(1,21)$. At $K=(134926,3594,131342,3594)$ the forced question is 131072, with a no reply. In the archive a positive reason encodes twice the question mask plus its reply. A reason of $-1$ is an ordinary obstruction.

**Upper bound.** Process observations from large supports down. At a split, each incoming set from one state, question and reply must go to one destination. Include singletons to cover every attained history. Join two sets when their union contains an incompatible pair. The graphs on these data admit two colors. Union the incoming sets within each color. A history may belong to both unions. Unsplit observations use the full attained set. Only two credit levels occur at each necessary split. Use the ordinary optimum of the smallest present credit, testing its price against every represented balance. On a forced question use the first destination containing the whole legal image. The final field of each archived split stores the resulting blocks, with a word for each credit. A key absent from the split list uses one block. The independent replay reconstructs even unsplit destinations and checks **332,601** and **289,403** legal state-question pairs. The counts meet the lower bounds. This construction needs neither a global rule for resolving overlaps nor a general sufficiency theorem about pair tests.

## A smooth calculation with an exact decision rule

[Integer comparisons](twentynine/curves.py) · [Measured orders](../artifacts/campaign29/curves.json)

For two successive questions put $P=t_1$, $Q=c_1+t_2$, $C=c_1+c_2$. With a continuation requiring $z$ the exact price is $\max(P,Q,C+z)$. In homogeneous coordinates propagate $(b^z,1)$ through the product of the matrices
\[
  \begin{pmatrix}b^{c_i}&b^{t_i}\\0&1\end{pmatrix}.
\]
The first coordinate is $A+B b^z$ with $A=b^P+b^Q$, $B=b^C$. Its base-$b$ logarithm gives a smooth function. The derivative in $z$ is $B b^z/(A+B b^z)$. It compares two orders by the sign of $B_1A_2-B_2A_1$ at every $z$.

For integral costs, the largest summand bounds the sum below and three times that summand bounds it above. At base four taking the floor after the logarithm recovers the exact price. An integer bit length suffices. For $d$ questions the same proof works with $b>d+1$. The sum still distinguishes many equal maxima before flooring.

There is also a direction theorem for two questions. If ordinary prices tie at $T=\max(P,Q)$, then $b^T<A\le2b^T$. If some larger continuation breaks the tie, the winning order has smaller $C$. Its $B$ is smaller by at least a factor $b$. For $b\ge2$ its derivative is strictly smaller. This argument uses integral costs and a common later continuation.

| Continuing yes replies | Compared order pairs | Strict reversals at a reachable balance |
|---|---:|---:|
| 0 | 178,350 | 418 |
| 1 | 51,322 | 392 |
| 2 | 4,680 | 4 |

For a reversal, both ordinary orders fit one attained balance, their strict order changes, and exactly one still fits at an attained continuation. For example the two-yes witness has balance 48, profiles $(44,30),(43,35)$ and continuation 14. The ordinary comparison favors the second. The new prices are 44 and 49.

Across 1,182,480 comparisons on continuations affordable on at least one route, the raw base-two score lost or tied 250 strict comparisons. Base four lost none. Both raw scores separated 748,749 true ties. The derivative test succeeded in all 989 comparisons where an entry tie broke. Retain the exact cost and its ties for decisions. The derivative only predicts which way a tie will break if it does.

## Carrying the whole image through a refill

[Fold tables](../artifacts/campaign29/fold.json) · [Constructor](twentynine/fold.py) · [Union attempts](twentynine/union.py)

The early signal here names the repeated bit $b$. Require the same deterministic table before, during and after $b,b$, followed by any two bit insertions. There is no public remaining-step counter. At every visit intersect all answer menus in the state. The [XXVIII pullback](campaign28_geometry.md#which-insertion-is-known-at-initialization) gives the cover lower bounds.

| Bit | 1 | 2 | 4 | 8 | 16 | 32 | 64 | 128 | 256 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Necessary | 298 | 308 | 314 | 292 | 312 | 298 | 312 | 313 | 308 |
| Realized | 298 | 310 | 316 | 292 | 312 | 298 | 312 | 315 | 310 |

The search routes each whole second-step set through every third letter. Each destination inherits the union of obligations for every fourth letter. Already assigned transitions must still work when an obligation grows. A failed greedy choice is recorded at its state and input. For four bits splitting the two initial pairs with $b$-image $\{391,422\}$ works. Forbidding this pair in the initial pullback cover raises its optimum by exactly two in each of the four cases. Hence a cheaper solution must allow this image somewhere. The result gives **314–316** for the repeated-letter family. A signal naming only the first bit with an arbitrary second letter still has the previous 326 construction. Distinct-letter cases and other signal alphabets retain their [earlier bounds](campaign28_geometry.md#which-insertion-is-known-at-initialization).

For union menus 7 and 11, try to delete a state by routing each incoming insertion separately, checking all induced votes, future insertions and one reset destination per source throughout the fibre. Ascending and descending passes each stop at 6,900 with 912 extra source occurrences. The [6,574 lower bound](campaign28_digits.md#overlapping-insertion-controllers) survives. These checks do not exclude recoloring several states at once.

## Homogeneous Pascal measurements

[Exact blending and signatures](twentynine/projective.py) · [Positive weights](twentynine/private.py) · [Measurements](../artifacts/campaign29/private.json)

For the [Gamma moments](pascal_projective.md), use control pairs $(m_\alpha C_\alpha,m_\alpha)$ with $C_\alpha=\sum_i(-1)^i(i+1)\alpha_i^2$ and indices starting at zero. Blend at the barycentre of the simplex. The denominator is exactly $k^{-h}$ at height $h$. Direct multinomial summation, repeated homogeneous blending and the predictive recurrence agree for shapes $(1/2,1/2,1/2)$ and $(1/2,2,3/2,1)$ at heights 2, 4, 8 and 16. The construction is a rational Bézier simplex. It uses no knot sequence.

### One signed coordinate area per generator suffices at arbitrary positive weights

Let $H$ be the current mass, $s=\sum H_i$, $p=H/s$, $d_i=e_i-p$, with all masses and increments $w_i$ positive. For the two-step order quadrilateral use
\[
 D_{ij}=\lambda_{ij}d_i\wedge d_j,\qquad
 \lambda_{ij}=\frac{w_i w_j}{2(s+w_i+w_j)}
  \left(\frac1{s+w_i}+\frac1{s+w_j}\right).
\]
This follows from the diagonals as in [the earlier calculation](pascal_projective.md). Adding quadrilaterals along a loop cancels the radial edges.

Each of the fourteen Work2 loops contains adjacent vertices $a=i+1,b=i+15$ for $0\le i<14$. Neither appears on any other generator. This remains true after contraction. Write $u$ for the predecessor of $a$ and $v$ for the successor of $b$. The coordinate $(a,b)$ of the loop area equals
\[
 L_i=(1-p_a-p_b)\lambda_{ab}+p_b\lambda_{ua}+p_a\lambda_{bv}>0.
\]
Only these three edges can contribute. On every other loop the two projected coordinates on each edge are proportional to $(p_a,p_b)$, so their signed area vanishes. This proves a diagonal inverse for **arbitrary positive weights and backgrounds**. Divide fourteen signed readings by the corresponding $L_i$. In particular the full coordinate-area array and a dense inverse are unnecessary for this family. Fourteen scalar linear measurements are minimal for fourteen freely varying real coefficients. Recipe and output labels still have to be kept separate on the fourteen gadget triangles.

The discrete metric check uses $g_p(x,y)=\sum x_i y_i/p_i$. For distinct letters the cosine is negative with square $p_i p_j/((1-p_i)(1-p_j))$. The replay computes scalar products and polygon areas directly on 41 and 29 vertices with two backgrounds and three choices of positive weights. Tripling both masses and increments leaves every measurement unchanged. At a fixed background $H$, the increments cancel from the cosine. Changing their relative sizes can change the angle when the starting masses also depend on them. A direct triangle area costs six oriented side contributions in this representation. A compiler that already exposes one signed occurrence can read that occurrence more cheaply.

### What survives when signed area vanishes?

Translate each closed polygon to a common base point. Form its signature as the ordered product of tensor exponentials of edge increments. A closed path has degree one zero and degree two its signed area tensor $A$. For two such paths the commutator has zero degrees one through three and degree four
\[
 A_i\otimes A_j-A_j\otimes A_i .
\]
Indeed the products in the two orders first differ by that term, and multiplying by the two inverses preserves the leading difference. The coordinate $(a_i,b_i,a_j,b_j)$ therefore reads $L_iL_j$ on the corresponding ordered commutator and its negative on the reverse. All other unordered generator pairs give zero there. This yields 91 independent readings on the exterior square. The code computes the degree-four coefficient directly with the factorial scale 24. Every pair passes all twelve weighted configurations. In the unit-weight panels removing any syllable from $ij i^{-1}j^{-1}$ also reintroduces a degree-two signal.

This identifies the indicated linear combinations of pair commutators. Higher nested commutators can have all these readings zero. No general homotopy decision or saving on matrix multiplication follows.

## Erasure and the jump statistic

[Determinant sweep](twentynine/pascal.py) · [Results](../artifacts/campaign29/pascal.json)

Keep the 56-attachment path and 25 deletion tests from [XXVIII](campaign28_history.md#pascal-erasure-beyond-equal-contents). The sign proof covers minima $m\ge20+32G$ at spread $G$. Sweep every remaining positive minimum by number of positive gaps.

| Positive gaps | Through spread | Addresses | Exact fallbacks |
|---|---:|---:|---:|
| 1 | 320 | 4,948,800 | 1,841 |
| 2 | 32 | 1,075,824 | 398 |
| 3 | 32 | 4,022,560 | 1,475 |

The modular certificates and exact fallbacks find zero singular deletions. Thus spread at most 32 suffices for arbitrary four-letter contents, and 320 for at most two distinct counts. On 3,812 additional indexed comparisons of the path with the seven selected tree exchanges, each tree passes all deletions. Group equal positive counts $t$ with multiplicities $u_t$. The loss statistic $\min_t v_p(tu_t)-\min_t v_p(t)$ takes values $(0,0),(0,1),(1,0),(2,0)$ at primes two and three on these tests. All four occur with invertible readings. These successes provide no classification of singularities. The previous exchanged-tree zero and 102-attachment fallback remain relevant.
