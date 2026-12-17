# Gadget composition IV · Marked transformations, second lifts and shared sums

**17 December 2026** · [Original scope](campaign4_plan.md) · [Research overview](../README.md) · [Reproduction](#6-reproduction)

The [Campaign IV-B extension](campaign4b.md) investigates Pascal composition,
Gamma laws, angles and Work2 relations, then tests their value for search.

Three decisions follow from this campaign.

* **Keep ordered replay in the compiler.** The square and one transverse direction certify integer signings on the 36 small supports and five side-three presentations. Two exceptional supports need a quadratic parity identity in the proof. Constructing and using the marks cost more than replay on the matched panel.
* **A first unrestricted lift can fail at the very next digit.** A five-output operation has rank eight modulo four and rank nine modulo eight. A determinant excludes every eight-product presentation. A separate seeded panel of 143 smaller presentations yielded 143 exact lifts over $\mathbb Z[1/3]$.
* **Reconsider edits under sharing.** On the pinned Oh–Kim–Moon host, replacing products 2 and 7 costs one extra addition under independent evaluation and saves one under sharing. All six cycle coordinates survive. Our shared costs are exact for binary disjoint-support sums of signed subforms with free signs and fan-out. The search holds product count fixed.

All indices below start at zero. The tensor is a collection of ordered coefficients in three named bases. The input labels, output labels, and the identification used for a square are part of the comparison. A simultaneous relabelling transports them once. We never choose a fresh permutation at each sample or precision.

## 1. Which marked transformations survive reduction?

### Two endpoints

Extend the [polynomial comparison](../poly_complex_atg_global.md#5-a-first-jet-separates-two-extensions) with a specified subobject and quotient. Put $x=T^h-3$, $h=3^n$, $f=x^d$, $g=(x-3)^d$ and
$$
 C_u=\begin{pmatrix}f&u\\0&g\end{pmatrix}
 \quad\text{over }\mathbb Z_3[T].
$$
The cokernel has first generator $e$ with $fe=0$, and a lift $w$ of the second generator with $gw=-ue$. Fix the inclusion of $R/(f)$ by $e$ and the projection to $R/(g)$ by $w$. Changing the lift by a multiple of $e$ changes the extension parameter by a multiple of $g$ modulo $f$. Therefore **the marked extensions agree exactly when $v-u\in(f,g)$**. Conversely, for $v-u=af+bg$ use
$$
 L=\begin{pmatrix}1&b\\0&1\end{pmatrix},\qquad
 R'=\begin{pmatrix}1&-a\\0&1\end{pmatrix},\qquad L C_u=C_v R'.
$$
Both maps have integral inverses. They induce the identity on the first summands and the two quotients. The inverse series for $g$ modulo $x^d$ uniquely determines the residue of $b$. For $d=2$ it is $(3+2x)/27$. For $d=3$ it is $(-3-3x-2x^2)/81$. Consequently the marked constant parameter is $u\bmod 27$ or $u\bmod81$, respectively. For the two positive generators the accompanying $a$ is $9-2x$ or $30-15x+2x^2$. The free decomposition over $\mathbb Z_3[x]$ with basis $1,T,\ldots,T^{h-1}$ preserves the divisibility test at every stage.

For $d=2$ the four **unmarked** classes have first-jet Smith exponents $(0,0),(1,1),(1,2),(1,3)$ at $u=1,3,9,0$ respectively. For instance $u=1$ and $2$ have identical profiles, and $L=R'=\operatorname{diag}(2,1)$ relates them. Its action on the first end disqualifies it with the marks fixed.

### Which jet?

For $u=0$ versus $3^d$, at least one of $x,x-3$ has valuation at most that of 3 at each scalar point. A local elementary operation can remove $3^d$. Those operations need not agree across points. The higher-order example shows precisely when the ambiguity disappears. In the following table the order is the power of $x$ set to zero. Entries are exponents of the nonzero columns per tower block, found by minors of the stack of $u I$ and multiplication by $g$.

| Power $d$ | Order | $u=0$ | $u=3^d$ |
|---|---:|---|---|
| 2 | 1 | 2 | 2 |
| 2 | 2 | 1, 3 | 1, 2 |
| 3 | 1 | 3 | 3 |
| 3 | 2 | 3, 3 | 3, 3 |
| 3 | 3 | 2, 3, 4 | 2, 3, 3 |

For $d=3$, $b=-1-x$ even gives a marked removal of 27 modulo $x^2$. The second jet is necessary. For each profile the 3-part of the index in the saturated image is $3^{\sum r_i}$, independently of the displayed Euclidean norm. For example $d=2$ at order two gives squared column norm sum $198+2u^2$. The indices for $u=0,9$ are 81 and 27. The basis $T^j x^i$ gives $h$ copies and multiplies both the squared norm and the sum of exponents by $h$ in that basis.

[jets.py](jets.py) checks reductions of the same polynomial maps at $h=1,3,9$, through $3^5$ and orders one through $2d$. Higher orders here check the full polynomial identity even where $f$ survives. Reductions truncate coefficients or reduce them modulo smaller powers of 3. Pullback sends $T$ at one stage to $T^3$ at the next and preserves $x$. The [power-basis check](../test_global_comparison.py) independently verifies the quadratic tower. These statements concern the specified polynomial extensions.

### Other marks

* For a loop on one Euclidean space we retain the same frame at input and output and transport its adjoint. The matrices $\operatorname{diag}(2,1)$ and its row swap have the same singular values and Smith factors. The commutators with their transposes are zero and $\operatorname{diag}(-3,3)$. Independent input and output permutations lose this distinction.
* On the [three-slot join](pascal.md#5-more-than-two-slots) with four letters, set $u_i=e_i-e_3$ for $i<3$. The 27 top generators are $u_i\otimes u_j\otimes u_k$. The 17-dimensional polynomial kernel is generated by differences in symmetric fibres. Swapping 0 and 1 in every slot permutes all 27 words by applying the swap in each position. The program emits the full column permutation and checks the images of the 17 differences. It negates $u_0\wedge u_1\wedge u_2$ in its unnormalized alternating tensor realization. The latter has 24 entries of magnitude one, zero one-slot sums, zero polynomial and zero derivative with one slot varied. In $A(x,x+s y,x+t z)$ the mixed $st$ coefficient at $(x,y,z)=(e_0,e_1,e_2)$ is 1. A rank comparison alone misses the sign of this map.
* For distinct input alphabets keep the colours. On the $9\times5\to5$ example below [higher.py](higher.py) expands the three factors along the segment from their binary representatives to the signed lift modulo four. The four coefficient tensors have squared norms $257,1116,832,0$. The linear and quadratic terms come from varying one and two factors respectively. The ordered evaluation at parameter one has the required reduction. This is a parameter jet, separate from a transverse input derivative or a correction of a 2-adic digit.

## 2. A certificate for integer signs

Let $E=F-T$ be the ordered error. At each output include all possible visits **and the target support**. Read the coefficients of $E(x,x)$ and the row vector of coefficients of $E(x,\mathbf1)$. The first reading loses one scalar per reciprocal pair. After both, the independent-entry kernel is the integral cycle lattice of the graph of reciprocal pairs. The [forest inverse](pascal.md#4-an-integral-inverse-for-bilinear-gadgets) reads one ordered coefficient per chord and solves the tree edges without division. [cycles.py](cycles.py) applies that inverse to the unit chord vectors to obtain the actual cycles. Under replacement it maps the old and new bases into the union by restriction to its chords and reconstructs every oriented edge there. The union can contain a cycle absent from both separate graphs.

### A smaller test on factorized supports

**Sufficient condition.** Keep zeros fixed and each occupied factor entry in $\{1,-1\}$. Assume the binary recipe matches $T$ modulo two. For a fixed output let $N_{ij}$ count visits before cancellation. Form a second graph using only reciprocal pairs where **both** directions satisfy $N_{ij}+|T_{ij}|\ge4$.

1. If the original graph is a forest the two readings already recover arbitrary coefficients.
2. Otherwise solve the two readings modulo four in sign bits, setting the first occupied entry in each input factor positive. On this affine solution space, certify $2E_{ij}=0\bmod8$ on every chord whenever the exact readings vanish. One sufficient identity is
   $$
   2 E_{ij}\equiv \sum_{a<b}(E_{ab}+E_{ba})\pmod8
   $$
   on the entire affine space for that output. A zero right side also works if the chord is already forced modulo four.
3. If the second graph is a forest at each output, the square and row readings certify ordered integer equality.

**Proof.** Each visit is a signed character of the sign bits. Modulo four this gives linear equations after subtracting the binary target and dividing by two. Modulo eight a character of affine parameters is a global sign times $\prod_{i\in I}(1-2b_i)$, of degree at most two on the Boolean cube. The same holds for any difference in step 2. Evaluations at the origin, the unit vectors and all pairs determine its coefficients by subtraction, without dividing by two. Exact square equality kills the right side. Hence the chord entries vanish modulo four. The forest inverse forces the entire error to vanish modulo four. For an exact square, the two directions of each remaining nonzero pair are opposites and each magnitude is at least four. The visit bound confines them to the second graph. Exact rows give a divergence-free flow there, necessarily zero. This last step uses integer magnitudes.

[marks.py](marks.py) implements this certificate independently of counting all signings. For the tangent comparison take the derivative $J$ at the binary factors with the same fixed zeros. If $P$ denotes an observation, the ambiguity inside the image of the allowed first variations is
$$
 \dim(\ker P\cap\operatorname{im}J)=\operatorname{rank}J-\operatorname{rank}(PJ)
$$
over $\mathbb F_2$. With both readings, zero loss means every affine solution has the same ordered residue modulo four. A known ordered lift pins that residue to zero. The implementation also checks the chord polynomial with zero right side in this case.

### The two exceptional recipes

The masks for one of the two are
~~~
(1,1,1) (2,4,15) (4,15,4) (10,10,12) (12,12,10) (14,14,14) (15,2,2)
~~~
The other reverses the four letter labels in all three legs, up to product order. The first has a triangle on letters $1,2,3$ at outputs $1,2,3$. The normalized affine space after the two readings has dimension four. Eleven evaluations prove the displayed quadratic identity for every chord, for each recipe. Eight points per recipe fail ordered replay modulo four. Each has chord error 2 modulo four, so the off-diagonal square errors sum to 4 modulo eight at each affected output. This explains why all 16 disappear over the integers. The second graph is a forest for every support tested.

### How many measurements?

The two small-input columns before the sign data distinguish the ambient ambiguity after squaring and after adding rows. Tangent losses use the same order. The final column minimizes the number of individual row coefficients **in addition to the entire square** for exact signings, separately for each recipe.

| Number of recipes | Pairs | Cycles | Tangent losses | Minimum rows |
|---:|---:|---:|---|---:|
| 4 | 2 | 0 | 0, 0 | 0 |
| 4 | 2 | 0 | 2, 0 | 2 |
| 4 | 3 | 0 | 1, 0 | 1 |
| 2 | 4 | 0 | 0, 0 | 0 |
| 4 | 4 | 0 | 1, 0 | 1 |
| 4 | 4 | 0 | 2, 0 | 2 |
| 2 | 5 | 0 | 0, 0 | 0 |
| 4 | 5 | 0 | 3, 0 | 3 |
| 4 | 5 | 1 | 2, 0 | 2 |
| 2 | 6 | 2 | 4, 0 | 4 |
| 2 | 9 | 3 | 7, 1 | 5 |

For the finite sign minimum, enumerate normalized solutions of the square modulo four, then replay every coefficient over the integers. For each false exact square collect its nonzero row addresses. Any sufficient subset must meet each such set. Branching on every member of one unmet set proves the minimum by induction. A **single minimum of ten scalar addresses** works across all 36 supports. In order $(\text{output},\text{row})$, use rows $0,1,2$ at outputs 0 and 3, and rows $1,2$ at outputs 1 and 2. This only minimizes selections from the given row coordinates.

| Panel | Pairs / cycles | Tangent losses | Modulo four, square / with rows / ordered | Integer, same order | Minimum rows |
|---|---|---|---|---|---:|
| 36 side-two supports together | 148 / 14 | above | 3,136 / 304 / 288 | 872 / 288 / 288 | 10 common |
| Block-26 | 2 / 0 | 2, 0 | 32 / 8 / 8 | 20 / 8 / 8 | 2 |
| Courtois–Bard–Hulme | 7 / 0 | 2, 0 | 1,024 / 256 / 256 | 448 / 256 / 256 | 2 |
| Laderman | 9 / 0 | 0, 0 | 4,096 / 4,096 / 4,096 | 4,096 / 4,096 / 4,096 | 0 |
| Oh–Kim–Moon | 26 / 6 | 3, 0 | 1,024 / 128 / 128 | 256 / 128 / 128 | 2 |
| Smirnov | 6 / 0 | 3, 0 | 4,096 / 512 / 512 | 1,920 / 512 / 512 | 3 |

For unrestricted entries the [Work2 triangle correspondence](pascal_routes.md#4-a-work2-transformation-on-the-actual-loops) supplies the common second direction $(1,1,0,0)$. A singleton misses the triangle on the other three letters. For Oh–Kim–Moon, $e_6$ after $\mathbf1$ gives a unit minor on each of the three cyclic outputs. These checks use integral determinants, so they persist over arbitrary coefficient rings. Changing just the second-leg identification across all 24 permutations and all 36 supports gives cycle totals $0,1,2,3$ respectively 648, 104, 64, 48 times. The sign certificate above fixes row-major identification.

### Measures and runtime

The 584 false integer squares have ordered squared error norms $8,16,24,32,40,48$ with multiplicities $152,164,128,88,40,12$. Their folded error is zero, so its real minimum-lift squared norm is zero in every case. More generally a fibre sum $s$ on $m$ allowed entries contributes $s^2/m$ to that minimum. Sum and difference coordinates on a reciprocal pair have determinant magnitude two and 2-adic exponents $(0,1)$. Across the small panel their combined index is $2^{148}$. The chord inverse instead splits the reading map over the integers and has index one in its saturation. A unit triangle has ordered squared norm six, folded norm zero and one primitive cycle coordinate. The [Work2 contraction and angle calculation](pascal_routes.md#4-a-work2-transformation-on-the-actual-loops) uses the same oriented basis.

Five local runs per method replayed the same 3,136 candidate signings. Each rebuilt its address plan and target readings. The full row method constructed the proof once per support. The minimum subset method included enumerating its calibration set and solving the hitting problem. The displayed updates count only the subsequent candidate checks. Candidate generation common to all methods is outside timing.

| Method | Visit addresses | Coefficient updates | Median milliseconds |
|---|---:|---:|---:|
| Ordered | 1,680 | 163,744 | 16.3 |
| Square and rows | 3,360 | 327,488 | 75.9 |
| Square and minimum rows per support | 1,999 | 238,400 | 289.3 |

These are local Python measurements, sensitive to implementation and load. Even with free calibration the marked loops here use more coefficient updates. They give a recovery theorem and diagnostics. Ordered replay remains the acceptance test.

## 3. An unrestricted obstruction at eight

### An operation whose rank jumps at any prescribed digit

**Construction.** Fix $m\ge1$ and put $n=2^m+1$. Use $n+4$ first input letters, $n$ second input letters and five output letters. The table entries below are **indices** of output basis vectors. Every cell has exactly one output, including cells labelled 0.

* Row 0 is constant 0.
* In rows $1\le i\le n$, use letter 1 except at $j=i-1$, where the letter is 0.
* In row $n+1+s$ for $s=0,1,2$ use letter $2+s$ in column $s$, and 0 elsewhere.

At $m=2$ this gives
~~~
00000
01111
10111
11011
11101
11110
20000
03000
00400
~~~

**Claim.** With arbitrary coefficients, the product rank is $n+3$ modulo $2^m$ and $n+4$ modulo $2^{m+1}$. These ranks are also achieved with signed units and zeros. The latter rank holds over $\mathbb Z$ and $\mathbb Z[1/3]$.

**Lower bounds.** Unfold on the first input. Take the constant column obtained by summing the five outputs at $j=0$, all $n$ columns for letter 1, and the columns for the three exceptional letters at their respective positions. Subtract the first row from all other rows. The square minor after this fixed column map has diagonal blocks $1,J_n-I_n,I_3$. Its determinant is $(-1)^{n-1}(n-1)=2^m$. Modulo two the middle block has exactly the all-ones line as kernel. This forces at least $n+3$ products at every precision. Modulo $2^{m+1}$ the determinant is nonzero. Any factorization through $n+3$ products would make it zero by multilinearity over the coefficient ring. This exclusion covers **every** binary minimum and every choice of higher digits. Reduction of thirds is valid at every power of two.

**Upper bounds.** Begin with the constant product giving output $e_0$. Each of the last three exceptional cells needs one correction with output $e_{2+s}-e_0$. For the middle block put $a_j=\sum_{1\le i\le n,\ i\ne j+1} e_i$ on the first input and $b_j$ for the second input basis. Over the integers add
$$
 \sum_{j=0}^{n-1} a_j\otimes b_j\otimes(e_1-e_0).
$$
Modulo $2^m$ use just the first $n-1$ products with second factors $b_j-b_{n-1}$. The discrepancy at the last column is $\sum_j a_j=2^m\sum_{i=1}^n e_i$ times the same output difference. This proves both bounds. As $m$ changes, the table changes too. The tests construct and replay the cases $m=1,2,3,4,5$, with determinant magnitudes 2, 4, 8, 16, 32 and respective rank jumps $6\to7$, $8\to9$, $12\to13$, $20\to21$, $36\to37$.

For $m=2$ the [executable control](higher.py) works with the binary masks
~~~
(511,31,1) (60,17,3) (58,18,3) (54,20,3)
(46,24,3) (64,1,5) (128,2,9) (256,4,17)
~~~
The unrestricted Jacobian and its augmentation have rank 124 on 152 coordinates. Removing 16 unit scalings leaves 12 binary parameters. The full projected error modulo eight is the constant mask 3 under the [descending pivot convention](second.py). All **4,096** normalized first corrections were substituted individually. The fixed-support ranks are both 43 and there is a single normalized correction. Its projected error is 3221225472. The unique normalized sign choice fails at eight too. The determinant argument is independent of the quadratic implementation. This example is visible on a cut, so it leaves open a genuinely nonlinear obstruction with every cut still liftable.

### A separate four-by-four search

Use `Random(4)` to draw 500 tables in row-major order with 16 independent calls to `randrange(5)` per table. Discard 71 draws missing an output. For the other 429, the output cut forces five products. [Enumerate minimum spaces](planes.py) through seven products. There were 168 draws above budget. Take only the first minimum recipe in iterator order for each of the other 261. One failed its first unrestricted correction. Require nonzero unrestricted cokernel and at most eight normalized parameters for exhaustive direct substitution. This drops 117, leaving 29 minima of size six and 114 of size seven. This is a deterministic selected sample. It gives no frequency estimate for all minima.

For each family first solve $J h=(T-F(z))/2\bmod 2$. Normalize the two input units per product, then interpolate the [full Boolean quadratic](campaign3.md) of $(T-F(z+2h))/4$ modulo two. For free coefficients reduce by the full image of $J$. For fixed supports use the occupied columns only, at both steps. For signs take the unique sign representatives and leave the residual unprojected. Compare **every value**, including every nonroot, to direct integral substitution followed by reduction. The counts pool normalized corrections of the selected recipes.

| Family | Presentations through 4 | First corrections | Roots through 8 | Presentations through 8 | Quadratics with mixed terms |
|---|---:|---:|---:|---:|---:|
| Unrestricted | 143 | 15,192 | 8,777 | 143 | 94 |
| Fixed support, odd entries | 119 | 158 | 155 | 119 | 2 |
| Signs | 119 | 158 | 154 | 119 | 3 |

All 154 sign roots replay exactly. That check matters because the elementary error bound can reach eight. At precision four, 24 presentations already require moving off support. Draw 25, tensor mask `43096495763680791773704`, has 12 unrestricted roots among 16 first corrections and fails the first fixed equation.

At precision eight, draw 453, mask `85602160984954111279236`, separates fixed and signed corrections for one parameter word. The recipe is
~~~
(1,4,24) (4,8,15) (5,11,12) (8,2,30) (12,10,6) (13,7,12) (15,15,4)
~~~
All four fixed corrections continue. In the sign coordinates of `second_error`, words 0, 1, 2 work exactly. Word 3 gives ordered error $+4$ only at cell 67. Change the output entry at index 2 of product 3 from 1 to $-3$. This keeps its support and residue modulo four and solves the tensor exactly. This separation concerns a correction inside a presentation that also has other sign solutions.

For the 143 unrestricted successes, the solver returned 119 signed, 18 additional integral and six fractional witnesses with denominators dividing 3. The latter draws are 25, 57, 198, 213, 420, 433. We verified each rational equality, denominator and compatible reduction through 256 in the original coordinates. These are witnesses of existence. The six cases might admit integral lifts by other choices. No reconstruction in this selected panel remains unresolved.

## 4. Compiling shared linear forms

### Finite model and exact search

Use three separate stages. The left and right stages request the signed input forms in product order. The last stage requests the nine output forms in the product symbols. A gate adds or subtracts two forms of **disjoint support**. Unary signs and fan-out are free. Every useful intermediate is a signed restriction of a requested form up to overall sign. No cancellation, constants, register cost or reuse across stages is allowed. All shared costs below refer to this model. Products are kept separate from additions.

[shared.py](shared.py) normalizes a form by making its first nonzero literal positive. A set of nonsingleton forms is feasible if it contains the demands and each member admits a bipartition with both signed children available in the set or as input letters. A circuit gives such a set by merging equal forms up to sign. Conversely, computing in increasing support order gives a circuit with at most one gate per member. Thus minimum set size is the optimum.

Start from the demanded set. Pick an unresolved member and branch on every possible set of missing children for a split. Any completion contains at least one branch. Count the gates already required. Among unresolved members with mutually disjoint pools of missing children add the minimum number of missing children for each. This lower bound is admissible even if the remaining pools overlap. A greedy completion supplies a constructive upper bound. The implementation uses a cap of 50,000 visited sets per stage and reports an interval if the bounds do not meet. It expands each final signed wire in the original inputs, checks disjointness and verifies the entire ordered interface.

**Output transposition.** Reverse a live circuit on $p$ inputs with $q$ outputs and $G$ gates, summing where wires used to fan out. Assume all inputs occur. From $2G+q$ original input-to-gate or output references, summing at $p+G$ live nodes costs $G+q-p$ additions. Disjoint supports mean there is at most one path between an input and any output. This property survives reversal, so the reversed gates have disjoint support too. Applying the same argument back gives equality of optima with this shift. This lets us optimize all three legs on nine letters. For the final stage add $R-9$ when the host contains $R$ products, then materialize and verify the actual output circuit.

The [independent graph test](../test_composition4.py) constructs all reachable sets by forward signed addition on three letters. There are ten possible nonsingleton forms up to sign. For each of the 1,023 nonempty subsets of demands the smallest reachable superset matched the optimizer. The tests also check the transposed graph when every letter occurs, capped intervals, invalid wires and a pair of demands where signs change the optimum.

### Reopening the windows

Use precisely the [Campaign III windows and ownership rules](campaign3.md#5-compiler-line--minimum-cost-signed-repairs). The comparison asks for the cheapest feasible **changed binary support set** in each window. Sign-only replacements on the original support set are outside this experiment. The initial candidate is the old independent optimum, repriced on the whole host. A failure to find any changed basis in that search already excludes one because its cost ceiling decreases only on success.

For each other possibility [shared_edits.py](shared_edits.py) starts again from all minimum companion spaces. A partial selection forces at least one nonsingleton gate per distinct binary support on each leg, including retained demands. Add the output shift. Different signs can increase this bound. This lower bound, compared with the shared incumbent, justifies pruning. There is no independent-cost cutoff in the reopened search.

For a spanning set of candidate columns, solve all unfolding rows at once with a vector right side. Pick an equation and branch on its first selected column. Exclude earlier columns of that equation, eliminate the selected column, and repeat. An independent basis has a unique such first choice and remains independent in the quotient. A zero equation among the remaining pivot rows makes completion to full rank impossible. Back substitution gives the missing labels. The tests compare the surviving sets against ordinary minimum-basis generation at several ceilings. For every competitive changed basis solve the normalized sign equations modulo four and traverse all their solutions, checking integer equality. This permits different signed costs on the same supports.

Install substitutions simultaneously on their owned slots. Every retained signed input pair and output column stays fixed, even when the new circuit uses a different internal gate to produce it. Replay the integer residual, all 729 ordered coefficients and the independent Brent checker. The output stage is verified as a signed map from individual products, before using their bilinear values. The reported witnesses include the selected gates and output references for the gains.

### Results with disjoint-support sharing

| Original host | Products | Independent | Left | Right | Output | Shared total |
|---|---:|---:|---:|---:|---:|---:|
| Block-26 | 26 | 32 | 5 | 5 | 22 | 32 |
| Courtois–Bard–Hulme | 23 | 107 | 22 | 19 | 36 | 77 |
| Laderman | 23 | 98 | 16 | 16 | 30 | 62 |
| Oh–Kim–Moon | 23 | 131 | 24 | 17 | 33 | 74 |
| Smirnov | 23 | 84 | 20 | 17 | 31 | 68 |

| Panel | Eligible | No changed basis | Cheaper | Equal | Dearer | Better than repricing the III choice |
|---|---:|---:|---:|---:|---:|---:|
| Cyclic | 101 | 69 | 2 | 4 | 26 | 16 |
| Six slots | 511 | 14 | 0 | 0 | 497 | 305 |
| Selected scattered | 60 | 32 | 8 | 6 | 14 | 3 |

The last column compares two changed choices, even if the original host wins. In 16 of those 324 cases the new winner actually costs **two more** independent additions than the Campaign III choice. The remainder change how an independent-cost tie is resolved. All 557 changed-window intervals closed. The panels overlap, and each starts from the original host.

**Two profitable pairs.** The following replacements work even when only the indicated two slots are consumed. Each string of signs lists a vector in row-major order with `.` meaning zero. The first two columns of forms feed the product and the last wires it to the outputs.

| Host and slot | Left | Right | Output |
|---|---|---|---|
| Courtois–Bard–Hulme 8 | `...++-...` | `........+` | `....--...` |
| Courtois–Bard–Hulme 19 | `.+......+` | `........+` | `.-......+` |
| Oh–Kim–Moon 2 | `+.-...-.+` | `.+.......` | `.+.......` |
| Oh–Kim–Moon 7 | `.++....--` | `.+.....+.` | `.+.......` |

* Courtois–Bard–Hulme gives $(21,19,35)$ for 75 shared additions, a saving of two. Independent evaluation goes from 107 to 102. Six scattered windows recover the same change.
* Oh–Kim–Moon gives $(22,18,33)$ for 73 shared additions, a saving of one. Independent evaluation goes from 131 to 132. Two cyclic and two scattered windows recover this change. Here sharing reverses the decision to keep the original.

**Charging for marks.** Count an extra reading per independent chord of the full before/after union, after the square and row readings. Use the same convention for keeping the original. This is a separate verification charge with arbitrary nonnegative weight per reading. Every such union contains the old graph. For all 557 reported winners the union attains that lower bound, zero in 552 cases and six in the five Oh–Kim–Moon cases. Consequently the winner remains optimal for every such weight. The JSON also retains the local residual graphs' maps, whose ranks can differ from the whole host's.

For the profitable Oh–Kim–Moon pair, the nonempty chord lists are $(2,8),(5,8),(6,8)$ at output 0, $(5,8),(6,8)$ at output 2, and $(6,8)$ at output 5. Both inclusion matrices at each output are identities. Thus even the marked cycle maps miss a change in shared cost. Different charges for constructing whole graphs or scheduling fan-out could yield different results.

## 5. Next decisions

1. Search for a rootless unrestricted quadratic with all cut minors still compatible with the budget. The table family in Section 3 provides a scalable control for rejecting cases already decided by a cut.
2. Keep the two profitable pairs as tests for a compiler allowing controlled cancellation. Transposition and the lower bound above use the unique-path property. Both need new proofs once paths can cancel.
3. For signs, search first for a support on which the large-error graph has a cycle, or where the chord parity identity fails. A failed sufficient condition leaves the actual sign question open. The cheap measurements merit another timing comparison only if they can be obtained from a representation that already computes them.

## 6. Reproduction

Use Python 3.11 or later at the repository root. The [Campaign I cache instructions](README.md#7-reproduce-the-campaign) fetch and verify the four named JKU presentations. Omitting `--cache` keeps the local Block-26 host and all small controls. No sibling checkout is needed. The commands write JSON to standard output, including full masks, quadratic coefficients, rational witnesses, costs and maps.

~~~sh
python -B -m composition.campaign4 marks --cache "$COMPOSITION_CACHE" > marks.json
python -B -m composition.campaign4 arithmetic > arithmetic.json
python -B -m composition.campaign4 shared --cache "$COMPOSITION_CACHE" > shared.json
COMPOSITION_SHARED=1 python -B -m unittest -v test_composition4
~~~

The optional full-window test uses the exported `COMPOSITION_CACHE`. The [broader suite](../test_composition3.py) also uses a C++17 compiler for the earlier independent table oracles.

~~~sh
COMPOSITION_QUADRATIC=1 COMPOSITION_HOSTS=1 COMPOSITION_SHARED=1 \
  python -B -m unittest -v test_composition test_composition2 test_composition3 \
    test_composition4 test_pascal test_pascal_routes test_global_comparison
~~~

For circuit replay the input letters are numbered from one, gates continue that numbering, and a negative reference means negation. Output references preserve multiplicity and order. The two profitable pairs above can also be replayed directly through `install` and `compile_host` without searching.
