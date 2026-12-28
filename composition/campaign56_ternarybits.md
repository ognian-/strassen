# Campaign LVI · When erasure forces three bits onto a single axis

[Haar means and the one-row comparison](campaign55_hintprices.md) · [Prediction](fiftysix/measurement_protocol.md) · [Panel](fiftysix/ternarybits.py) · [Exact brackets](../artifacts/campaign56/ternarybits.json) · [Tests](../test_composition56_ternarybits.py)

Three arbitrary scalar projections, each reporting one bit, must tolerate the loss of any one answer. On an undisclosed choice of two orthogonal unit-norm means, the best possible error is **0.77266446…**. Measuring one axis with three different quantizers attains it. If a failed reading can be replaced after identifying the failure, the best error is **0.5**. Both installations finish before learning which mean is wanted.

This comparison allows arbitrary deterministic quantizers, including disconnected bins. Each sees just its own projection. The three precommitted measurements share no intermediate outputs. The two **survivors** are available when the address is disclosed. With only two readings installed and one erased, duplicating [LV's optimal one-row measurement](campaign55_hintprices.md#bounded-precision-before-the-address) is exact since either survivor must suffice alone.

## A sharp pair theorem

Use the Euclidean unit ball and two unit targets of inner product $0\le\rho\le3/4$. Put
$$
 \alpha=\sqrt{(1+\rho)/2},\qquad \beta=\sqrt{(1-\rho)/2},\qquad
 t=(1-\beta)/(2\alpha).
$$
The minimum worst absolute error after one erasure is
$$
 E=\tfrac12\left(1-\alpha t+\beta\sqrt{1-t^2}\right)
   =\tfrac12\left(\alpha t+\beta(1+\sqrt{1-t^2})\right).
$$
Indeed in orthogonal coordinates $z,w$ the targets are $x=\alpha z+\beta w$ and $y=\alpha z-\beta w$. Partition $z$ at $-t,0,t$ and transmit the two bits of the bin index and their parity on three copies of that row. Any two recover it. The outer positive bin gives range $[\alpha t-\beta\sqrt{1-t^2},1]$ for either target. The positive central bin gives $[-\beta,\alpha t+\beta\sqrt{1-t^2}]$. The two widths agree. Take midpoints and use sign symmetry on the other bins.

### Why different projections cannot improve it

Restrict all inputs to the target plane. Its answer image is the ellipse
$$
 x^2-2\rho xy+y^2\le 1-\rho^2.
$$
Suppose a smaller error were possible. Call answers incompatible if they differ by more than $D$ in either coordinate, where $D<2E$ is sufficiently close to $2E$ and above twice the proposed error. Incompatible answers need three-bit words differing in at least two positions. Three pairwise incompatible answers therefore have the **same bit parity**. Subtract the first word by XOR. The other two must have weight two, since weight three leaves no possibility for the third word.

If some two projections restrict to parallel rows, including a zero row, retain those two. They supply at most four symbols from one direction. For one of the targets its absolute correlation $\lambda$ with that direction is at most $\alpha$, by the top eigenvalue of the two-target Gram matrix. At projection $u$ after a possible sign choice its range is $\lambda u\pm\sqrt{1-\lambda^2}\sqrt{1-u^2}$. The acceptable estimate intervals at $u=-\lambda,-t,0,t,\lambda$ are pairwise disjoint or some interval is empty. Indeed the successive separation conditions reduce to
$$
 D<1-\lambda t+\sqrt{1-\lambda^2}\sqrt{1-t^2},
 \qquad D<\lambda t+\sqrt{1-\lambda^2}(1+\sqrt{1-t^2}).
$$
The first right side decreases to $2E$ at $\alpha$. The second is concave, at least $2E$ at each endpoint of $[0,\alpha]$. If $\lambda\le t$ the central spread alone already rules out the proposed error since $\sqrt{1-t^2}>E$ in this range. Thus four reports cannot suffice.

For three pairwise nonparallel projected rows, **on every connected open patch of fixed parity each bit is constant**. Locally take two scaled projections as coordinates $a,b$ so the third is $a+b$. The equation is $f(a)+g(b)+h(a+b)=c$ in $\mathbb F_2$. Taking a small square of side $s$ and summing its four equations gives $h(a+b)=h(a+b+2s)$. Thus $h$ is locally constant, as are the other two. Connectedness finishes the argument. No continuity of the quantizers was assumed.

Draw the following overlapping patches, all open relative to the interior of the ellipse. Write $c=D-1$. There are positive $u,v$ with
$$
 c<u<D-v<\beta<v,\qquad 2v>D,\qquad
 u^2+2\rho uv+v^2<1-\rho^2 .
$$
At $D=2E$ use the boundary values $u_*=\beta\sqrt{1-t^2}-\alpha t$, $v_*=\beta\sqrt{1-t^2}+\alpha t$. Their opposite-sign pair is on the ellipse. Here $u_*>0$ follows from $t<\beta$, $u_*<\beta<v_*$ and $2E-v_*=\beta$. For $D$ slightly smaller decrease both coordinates by half the decrease in $D$. This proves the strict conditions.

* In the upper left quadrant write coordinates $(-X,Y)$. The patch $X>c,Y>D-v$ has constant parity. Every point forms an incompatible triple with $(1,\rho)$ and $(-u,-v)$. The patch $X>D-v,Y>c$ works using $(-\rho,-1)$ and $(v,u)$. They overlap since $D-v<\beta$ and the ellipse contains the open square $|x|,|y|<\beta$. Hence the bits are constant on the union. All four quadrant versions work with the same inequalities, using the corresponding axis extrema and signed points, since the opposite signs impose the more restrictive ellipse test.
* The upper and lower left patches have different words, as witnessed by $(-u,\pm v)$. The points $(-v,\pm u)$ on those same patches therefore have different words too. They have equal parity from the triple with $(1,\rho)$. Every point with $x>D-v$ is incompatible with both, so its parity is forced. Indeed for two distinct same-parity three-bit words, a word differing from each in at least two positions must have that parity. Thus the whole right cap has one fixed word.
* The left, top and bottom caps are constant by the same argument. Adjacent caps overlap since $D-v<\beta$. Opposite caps would have the same word, contradicting incompatible interior points near opposite extrema.

This proves the bound. The obstruction uses the separateness of the three measurements. With post-failure rereading, on the orthogonal pair read the signs of $x$ and $y$, replacing the missing sign if necessary. Error $1/2$ follows by midpoints. The origin and the four axis extrema are mutually at distance at least one in the maximum norm, so four transcripts cannot do better.

## The whole sixteen-cell experiment

Use [LV's](campaign55_hintprices.md#information-and-timing) normalized Haar means, where two different cells have inner product equal to their common prefix length divided by five. One of $L$ letters is sent before installation. The remaining address is disclosed only after every measurement. With eight through fifteen letters the sharp erasure error is **0.5744661…**. Some class contains two cells, with correlation at most $3/5$. The formula increases in $\beta$ by substitution of $t$. Grouping siblings in eight classes attains it. With sixteen letters and $M$ symbols per reading, the exact error is $1/M^2$. Split one of $M^2$ equal bins into two digits modulo $M$ and send the digits plus their sum. Conversely two survivors give at most $M^2$ symbols on a whole interval.

The archive gives certified bounds for **every** $L=1,\ldots,16$ and $M=2,4,8,16$. The following display rounds outwards, with $M$ the alphabet of one reported scalar.

| Letters | $M=2$ | $M=16$ |
|---:|---:|---:|
| 1 | 0.82474–0.91770 | 0.77463–0.85366 |
| 2 | 0.71531–0.82475 | 0.63252–0.72929 |
| 3 | 0.71531–0.81998 | 0.54781–0.72929 |
| 4 | 0.65059–0.71532 | 0.44734–0.55902 |
| 8 | 0.57446–0.57447 | 0.03952–0.12500 |
| 16 | 0.25 | $1/256$ |

* For $L<16$ some pair has prefix length at most $h=\lfloor\log_2L\rfloor$. Use its binary obstruction at $M=2$. For general $M$, $M^2$ transcripts cover that pair's ellipse by squares of side twice the error. Even the inscribed rectangle of sides $2\alpha,2\beta$ in the rotated plane yields error at least $(1-\rho^2)^{1/4}/(\sqrt2 M)$.
* Fix one erased position. Across all letters the surviving spans together have dimension at most $2L$. The unnormalized Gram spectrum is $16,16,8,8$, four 4s and eight 2s. Hence at some address the fraction of target norm squared captured by its own span is at most the sum of the top $2L$ eigenvalues divided by 80. Vary inputs along this projection and one orthogonal residual direction. Even a joint $M^2$-symbol quantization then faces the [LV interval lower bound](campaign55_hintprices.md#bounded-precision-before-the-address) at that squared correlation. This strictly strengthens the exact-row comparison when the projection is incomplete.
* For upper bounds use the optimal one-row LV classes and the modular two-digit code. Alternatively buy the first $h$ address bits and, on each such class, measure the two-dimensional span of the two child mean vectors. Each target has projected norm squared $a=(h+2)/5$ by the constant and first $h+1$ Haar readings. Take three unit directions at $120^\circ$ in this span, quantizing each to width $2/M$. Express any unit vector in the two surviving directions with absolute coefficient sum at most two by inverting the two-by-two matrix. Thus error at most $\sqrt{1-a}+2\sqrt a/M$ suffices. For $L=16$ use the one-address code throughout.

Errors remaining between the bounds are open. At eight letters the wide alphabet needs two dimensions to get below the one-row residual floor, yet at a binary alphabet a single repeated axis attains the exact optimum. Requiring connected quantizer bins, independent measured directions, or a replacement of an unavailable physical coefficient changes the comparison. The proof makes no such identification.
