# LX · The number of returns needed to see an interaction

[Forecast](sixty/rings.md) · [Jones pilot](context/irreducibility.md) · [Verifier](sixty/rings.py) · [Results](../artifacts/campaign60/rings.json) · [Integer installation](campaign60_joint.md) · [Middle coordinates](campaign60_middle.md)

A context that retains every proper marginal can still lose a distinction in a **single individual's joint responses**. On a Boolean box there is an exact price. It depends on which terms are left *after* inclusion–exclusion. On the Jones chart the price changes again when the law permits a continuous motion along a tie.

## A covering theorem for legal returns

Let $f$ be any binary reading on $n>0$ named controls. On one draw $x$, a query keeps any chosen set $K$ and returns every other control to zero. It reports $f(x\cap K)$. Every query starts from the same original draw and can use previously reported bits. Compare the uniform even and odd populations. Price the first **difference in transcript law**, without claiming perfect identification of an individual or a finite-sample confidence guarantee.

Write $f(x)=\sum_T c_T\prod_{i\in T}x_i$ by Boolean inversion over the rationals. The minimum worst-case number of queries is

$$
 \kappa(f)=\min\left\{k\mid T_1\cup\cdots\cup T_k=[n],\quad c_{T_j}\ne0\right\},
$$

infinite when some axis is inessential.

Every transcript leaf at depth $k$ has indicator a product of $k$ functions of the form $f(x\cap K)$ or $1-f(x\cap K)$. Each surviving monomial of the product is supported on a union of at most $k$ surviving supports of $f$. Only the full support contributes to the parity contrast. This proves necessity even for adaptive choice and, by conditioning, randomization independent of the draw.

Conversely, Möbius inversion in the keep set gives

$$
 c_Tx^T=\sum_{K\subseteq T}(-1)^{|T|-|K|} f(x\cap K).
$$

Multiply these identities for an optimal cover. The left has a nonzero full coefficient. Hence **some single product** of $k$ legal responses on the right has nonzero parity contrast. The decoder only needs that one joint event. Using different draws for the factors, or summarizing each marginal separately, invalidates the attainment proof.


### An unbounded cost even with two-input operations

Set $F(x)=[12\lor23\lor34]$, with $ij$ denoting a product. Its multilinear expression is $12+23+34-123-234$. No term meets both outer positions 1 and 4. Compose this mask on four disjoint copies of the previous level, starting from individual bits. After $h$ levels there are $4^h$ bits and the minimum is exactly $2^h$.

Every surviving monomial misses one of the outer blocks entirely. Recursively covering the first and fourth blocks therefore requires disjoint lists of at least $2^{h-1}$ each. For attainment, suppress the last two blocks and take aligned successful queries on the first two children, leaving their AND. Repeat with the blocks reversed. By induction the product is the all-one indicator. The explicit two-level keep masks, low bit first, are 51, 204, 13056 and 52224. The 65,536-value transform has 325 nonzero coefficients. Every support includes at most one of the four extreme leaves indexed by bit mask `0x9009`.

This example also specifies how to build the mask. At one vertex use a Jones panel on $(B,A,C,1)$ for $B(A\lor C)$ and another on $(C,D,0,0)$ for $CD$, then take their union. This is a declared Boolean circuit with fixed constants. It costs two panels per internal vertex if fully materialized, or $2(4^h-1)/3$ in all. It makes no claim that the original physical Jones box admits a single path observation. If the outputs before the last union are both free, any one transcript can depend on all four children. To test for a saving, at the root keep both outputs and use aligned full-AND child tests on **all four** groups simultaneously. The product at that root is $BCD$ and misses $A$ because the $BC$ branch absorbed it. Thus simply multiplying the two outputs still fails. In fact every function of those outputs is a linear combination of one, $AB\lor BC$, $CD$ and $BCD$. The outer-block obstruction persists for that particular wiring.


By contrast, expose **all three** products $AB,BC,CD$ before union. They cost three separate binary readings on the children, with two outer products alone sufficient for the all-one test. At one depth the extra disclosure reduces the number of keep settings by a factor two. There are still two separate readings per setting. If the outputs arrive as an unordered three-bit bag, the event of all three being one is available and is equivalent to all four children being one. If the report retains just whether the bag is empty, the $2^h$ obstruction returns. An anonymous common reference can be sufficient where irreversible aggregation is expensive.

## Does the specialized resolution see more?

Use squarefree forbidden monomials with nonempty supports forming an antichain $E$ in $n$ variables. Put $K=\{A\mid e\not\subseteq A\ \forall e\in E\}$. Specialize a free resolution of the quotient at a point with active support $A$ and take homology **after** specialization. Denote the ranks by $b_i(A)$. The polynomial recorded here is the unnormalized even-minus-odd sum

$$
 H(u)=\sum_{A\subseteq[n]}(-1)^{|A|}\sum_i b_i(A)u^i.
$$

On a forbidden point all groups vanish. At a permitted point the active variables are invertible, so the local minimal monomials are the inclusion-minimal $e\setminus A$. The active regular parameters are free. In particular $b_0$ is the permitted-state bit. Compute $b_i(A)$ by summing, over $W\subseteq[n]\setminus A$, the rational reduced homology in dimension $|W|-i-1$ of the induced complex of $\operatorname{link}_K A$ on $W$. This is the labelled Hochster calculation. To see the grading, tensor the quotient by the Koszul complex of the inactive variables. A squarefree multidegree $W$ has basis the allowed faces $G\subseteq W$ paired with the exterior monomial on $W\setminus G$. The boundary inserts a vertex into $G$ with exterior sign, the augmented coboundary up to orientation. A repeated variable contracts the piece by matching it in or out of the exterior part. Thus the finite calculation suffices.


There is a second way to locate the signal. Write $r_i(A)$ for the ranks of the differentials in any one fixed finite free resolution. After the alternating sum on $A$, the constant free ranks disappear. Consequently

$$
 H(u)=-(1+u)\sum_{i\ge1}u^{i-1}\sum_{A}(-1)^{|A|}r_i(A).
$$

For each marked coordinate $j$ the inner contrast is the negative of the contrast over the remaining axes of the **rank gained on activating $j$**. On a Taylor resolution, dropping generator $e$ from a subset $L$ of generators is allowed precisely if $e\setminus\bigcup(L\setminus\{e\})\subseteq A$. This provides a direct deletion calculation. In particular every differential can gain rank somewhere and still have zero top increment. A full multidegree in a minimal resolution and a nonzero top interaction of specialized ranks need separate tests.

### All antichains through five axes

The catalogue excludes the unit ideal and includes the empty family. It partitions the labelled tables into permutation orbits, computes the ranks by integer elimination, weights by the exact size of each orbit and checks the physical return prices separately. An absent axis occurs in no minimal forbidden monomial. A rescue has zero contrast of the single failure bit and nonzero $H$. A miss has essential dependence on every axis and $H=0$.

| Axes | Absent axis | Visible in failure | Rescued | Missed |
|---:|---:|---:|---:|---:|
| 1 | 1 | 1 | 0 | 0 |
| 2 | 3 | 2 | 0 | 0 |
| 3 | 10 | 9 | 0 | 0 |
| 4 | 53 | 98 | 16 | 0 |
| 5 | 686 | 5,724 | 1,030 | 140 |

For the path $H=u+u^2$. Its empty activity has ranks $(1,3,2)$. The four legal singleton and three legal two-site activities have ranks $(1,2,1)$. Their signed sum gives the result even though the full monomial in the failure bit cancels. There is also no full-support Betti class at the origin. Distinguishing the two mechanisms requires the fibres away from the origin.


Exactly three relabelling classes account for all five-variable misses. Even the *whole distribution* of the unlabelled Betti vector is equal under the two parity laws in each row. Here a marked test asks whether the indicated residual monomial is a minimal generator after the active variables have become units. Every contrast is even minus odd in counts, divided by 16 for probabilities.

| Forbidden supports | Labelled copies | First marked test with contrast | Pair of keep sets with joint failure contrast |
|---|---:|---|---|
| 12, 13, 14, 235 | 60 | 1 and 23 together, $+1$ | 145 and 2345, $-1$ |
| 123, 124, 125, 1345 | 20 | 23, $-1$ | 123 and 1245, $+1$ |
| 123, 124, 135 | 60 | 23, $-1$ | 1245 and 1345, $+1$ |

In the first row even **every separate multigraded Betti mean** has zero contrast. Retaining a pair on the same fibre repairs that loss. In general the complete joint record of marked minimal generators identifies the all-inactive activity whenever every variable occurs. At that activity the union of the generator supports is full. At any other activity some active variable is absent from every residual generator. This observation is sufficient for detection, without recovering every individual activity.

The two physical returns work on all 1,170 essential five-variable families whose single failure bit misses the distinction. The program checks this twice, via the support covering number and via intersections of the actual return sets. In one direction the resolution reveals a hidden interaction in the path. In the other direction the context of joint logical queries prescribes which data to retain in the resolution.

## Back to the physical Jones chart

Use $A,B,C,D$ as the activities of $t,s,h,w$ in [both verified settings](context/irreducibility.md#1-one-actual-jones-chart-with-four-independent-switches). Recheck the fourteen equations symbolically before projecting to the logical test. The displaced signed box admits the small signed motions from [the loop experiment](context/irreducibility.md#3-the-missing-winding-is-physically-accessible). Use the nonnegative heights for the failure comparison. On the displaced chart take failure of the **extra** reading relative to the installed baseline.


At one positive height per active variable, $-Q_{11}=\alpha AB+\beta ACD$ with positive constants. A return replaces its activity by zero on the suppressed labels. No legal setting gives a signed-mean contrast. The fourteen signed means all agree since each other term uses a proper subset. Nevertheless the unintended failure bit $AB+ACD-ABCD$ occurs twice on the eight even and three times on the eight odd states. The mean total squared energy differs by $\alpha\beta/4$ since the cross term is $2\alpha\beta ABCD$. Two controlled suppressions exposing $AB$ and $ACD$ separately also suffice if responses stay paired by individual. Their separate means are equal under the two laws. At fixed height and known gains, a single real-valued sample also retains the failure bit by thresholding at zero. This last assertion needs nonnegativity.

At the Boolean interface alone the shared coordinate $Y=AB+CD$ permits the interpreter $AY-Y(Y-1)/2$. Over the rationals it is quadratic and cannot be affine since at $A=1$ the three answers are $0,1,1$. Over the integers the values at 0 and 2 would have to agree modulo two, excluding **every** integral polynomial in those installed coordinates. Twice the answer has an integral quadratic interpreter. Retaining $AB,ACD$ separately instead gives the ordinary integral union formula. A labelled product and an installed sum have different arithmetic costs. These results concern the Boolean stage and the supplied germ. They do not lower an ambient degree or variable budget in the [shared-coordinate polynomial problem](campaign59_hinges.md).

For the quotient by $(ts,thw)$ the signed Betti contrast is $1+u$. Now compare the two legal ways to drive the dimension observer, with the complex installed before substitution. Each even subset of zero controls contributes $(1+u)^{|S|}$. In the first substitution the zero flags are $1-A,1-A,1-B,1-CD$. Only the fourfold term uses all axes and its signed contrast is $-(1+u)^4$. In the second the flags are $0,0,1-AB,1-ACD$. The pair contributes $+(1+u)^2$. Divide these three answers by eight for means. All three are computed on the same permitted points. The signs distinguish which equations and relations were retained.


### The tie changes the legal derivative

Use the original positive analytic units. For $s=hw=y$ with $t,h,w>0$ small, the two terms are

$$
 P=t y(2H+t y),\qquad Q=q y(4/5-y/25)
$$

with $q=q(t)>0$ and $H=\sqrt{1+4q}$. Suppose their gains are unknown constants common to both readings. At fixed $t$, every all-or-zero physical return respecting the tie at the same positive heights gives either the original sum or zero. The ideal has reduced to $(thw)$ and the two gains cannot be separated this way. Suppressing $s$ while keeping $hw\ne0$ remains legal only when performed before the tie.

Now permit motion **on** the tied family. Differentiating along $y$ (for example move $h$ at fixed $w>0$ and adjust $s$) gives

$$
 P Q'-Q P'=-t q y^2(2H/25+4t/5).
$$

For two positive settings $y,v$, the corresponding determinant is $-tqyv(v-y)(2H/25+4t/5)$. Hence either a derivative and value or two distinct positive settings recover both gains exactly, with no transverse motion. The degeneracies at $t=0$, a zero setting or identical settings are genuine. The price diverges near them under measurement error. Common gains matter. If each reading can have fresh gains the two equations no longer act on a single unknown pair.

Changing to $w=h$ instead leaves the suppression of $s$ fully legal. Its two monomials become $ts,th^2$. The pullback retains its single syzygy $(h^2,-s)$ without positive homology, while the component along $s=h=0$ has length two generically. Under the first tie $(ts,thw)\to(ty,ty)$ the old kernel is generated by $(1,-1)$ and the old relation maps to $y(1,-1)$, leaving $H_1=R'/(y)$. Recovering the **gains** by motion does not restore the eliminated normal variable or make the suppressed return legal. This is the first point where changing the decision date separates three claims about the same underlying readings.

Replay with `python -B -m composition.sixty.rings --out /tmp/rings.json`. The finite computations use characteristic zero. The covering result is for binary observations with every keep set allowed. In particular it must be recomputed for coupled keep sets.
