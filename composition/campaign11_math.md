# Campaign XI · What the arithmetic mass forgets

**19 December 2026** · [Main report](campaign11.md) · [Proposal and historical sources](campaign11_rdic_fox.md) · [Digit and lift code](eleven/digits.py) · [Clock and jet code](eleven/fox.py) · [Checks](../test_composition11.py)

The arithmetic mass of an integral matrix measures its nonzero Smith factors prime by prime. XI tests two ways that information can disappear. When two observations must apply to the **same loop**, the relative positions of their liftable subspaces matter. When two factors use the **same random scale**, the highest integer logarithms fail to detect the dependence. Both tests give small exact witnesses.

## F. Changing the digit complex

Keep the six carry charts ordered as $2,4,8,10,12,16$. Start from [X's based loops](campaign10_digits.md). Reconstruct every legal square from IX's integer endpoints. For each endpoint $z$, vertices of its route graph are the possible intermediate integers $a$ on paths $n\to a\to z$. Attachments identify pairs of these vertices. A basis consists of one route per component, returning by the least route, omitting that reference itself. Compute carries in **all six charts** even if an increment came from a single chart.

### Three different deletions

At 3,085,553 the full map on 46 loops has rank 24 and Smith factors $1^{23},4$. Projecting its **output** retains the four exactly when charts 2 and 10 are both present in the [pilot census](../artifacts/campaign11/rdic_fox_pilot.json). To remove a **source** base instead, keep a square if another source still supports its four integers and rebuild the graph on routes of retained squares. The results are different.

| Source removed | Loop rank | Carry rank | Nonunit factors |
|---|---:|---:|---|
| 2 | 46 | 24 | 4 |
| 4 | 45 | 23 | 2 |
| 8 | 26 | 15 | None |
| 10 | 26 | 22 | 4 |
| 12 | 31 | 22 | 2, 2 |
| 16 | 24 | 14 | None |

Base 10 is necessary for **reading** this order-four obstruction. Its own squares are dispensable for **generating** it. Removing 8 or 16 eliminates every nonunit factor on this panel. The other two centres have only units after each source deletion.

For a **single route deletion**, retain all other route edges, including any partner left isolated, and rebuild the incident faces. All 4,654 deletions preserve both ranks and the nonzero factors, split as 1,436, 1,516 and 1,702 by centre. Here the face pairs at a given endpoint are disjoint. The partner represents the same class and has the same carries. This explains the immunity to one deletion and why it need not extend to deleting a family of routes.

Change the increments by allowing only $|\Delta|=d b^j$ with $1\le d\le D$ on both axes of a supporting chart, stripping full powers of $b$. Rebuild as in source deletion. In centre order 294001, 1524181, 3085553 the loop ranks are $(0,0,0)$ for $D=1$, $(1,0,3)$ for $D=2$ and $(5,0,4)$ for $D=3$. The carry maps are injective with saturated image in all nine cases. This severe restriction loses much of the original domain. Reversing the original integral basis preserves every factor as required.

### Attachments and ordered words

On the fixed graph, add faces of decreasing minimum support from six to one. Each attaching boundary has zero signed carry. Passing to the quotient preserves the image, and each independent new relation removes a kernel direction. The code checks every level, including that the final basis loops already occur as distinct letters at every earlier level. See `filtration` in the [results](../artifacts/campaign11/digits.json) for threshold, faces, loop rank, kernel rank and marked survivors.

| Centre | Unfilled loop rank | Final loop rank | Image rank | Kernel before → after |
|---|---:|---:|---:|---:|
| 294001 | 765 | 47 | 26 | 739 → 21 |
| 1524181 | 790 | 32 | 18 | 772 → 14 |
| 3085553 | 897 | 46 | 24 | 873 → 22 |

Choose fourteen final loops in increasing or decreasing $|z-n|$, breaking ties by $(z,a,y)$ for the loop $(n,a,z,y,n)$. This rule uses no carries. Identify them in order with [VII's fourteen Work2 words](campaign7_walsh.md#work2-and-ordered-relations), giving the rotation letters zero carry. Descent to the original target requires every selected column to vanish. **All six raw markings fail.** The count column below gives the number of nonzero selected columns.

The universal quotient target for these identifications is $\mathbb Z^{192}/\operatorname{im} C_{\rm marks}$. Its torsion and the remaining image rank are measured separately. Each equality eliminates a free digit letter. The combined binary rank at every width is VII's rank plus the number of unmarked letters. At width eight only those unmarked letters remain. The kernel column gives free rank, even when the new target has torsion.

| Centre | Order | Count | Rank killed | Target torsion | Image left | Kernel at eight | Control kernel |
|---|---|---:|---:|---|---:|---:|---:|
| 294001 | Near | 13 | 10 | None | 16 | 17 | 7 |
| | Far | 14 | 14 | None | 12 | 21 | 7 |
| 1524181 | Near | 14 | 8 | None | 10 | 8 | 0 |
| | Far | 14 | 14 | None | 4 | 14 | 0 |
| 3085553 | Near | 14 | 10 | None | 14 | 18 | 8 |
| | Far | 14 | 14 | $\mathbb Z/2$ | 10 | 22 | 8 |

For the positive control, reorder by the very same endpoints and **then** perform integral Nielsen elimination. Choose the first fourteen primitive kernel letters. All six controls descend with the original target, leaving the full image and fourteen fewer kernel letters. The archive gives each control word back in the original numbering. For every raw marking the commutator of the first two untouched letters survives by projecting off the rotations to a free group on those letters. For instance the far marking at 3,085,553 leaves $[g_8,g_9]$ with degree-two Magnus term $X_8 X_9-X_9 X_8$ in one-based notation. Its signed flow vanishes. The stored Magnus indices start at zero.

**Renew digit geometry** on minimal sets of route components whose removal changes the image lattice. Keep the [prediction stop rule](campaign9_digits_results.md). These are selected centres.

## G. Real-dimensional incidence and common lifts

In the common integral loop basis of width $m$, write
$$
 F_k(C)=\{\bar x\in\mathbb F_2^m:\exists x\equiv\bar x\pmod2,\ Cx=0\pmod {2^k}\}.
$$
The [proposal](campaign11_rdic_fox.md#3-rdic-gives-the-local-mass-a-real-dimension) relates its expected codimension at a geometric cutoff to the local arithmetic mass. Here we retain the actual inclusions. For each of 189 maps the [archive](../artifacts/campaign11/rdic.json) stores `extend`, the successive independent **constraints** on $F_1,F_2,F_3$. Accumulate the lists through level $k$ and take their binary nullspace. Bit zero denotes loop one. A stack uses the same ambient coordinates. Every inclusion is the identity on the smaller subspace.

Start with the integer row lattice $R$. Replace it successively by $(R\cap 2\mathbb Z^m)/2$, which includes $R$. After $k-1$ steps reduction modulo two spans $F_k^\perp$. Indeed in integral Smith coordinates each nonzero pivot loses one factor of two per step until odd. Equivalently, a constraint at step $k$ is represented by $y^\top C/2^{k-1}$ with integral entries. Binary row elimination yields retained pivots and even residual rows. Divide the latter by two and double the recorded multipliers of the former to use the next common denominator. Each new constraint has a dual row combination and a parity direction it detects. Direct Smith counts agree at all levels. The largest two-adic exponent is two here.

There are 186 ordered extensions by one missing chart per centre. The dimension gap
$$
 \dim(F_k(C)\cap F_k(D))-\dim F_k([C;D])
$$
vanishes everywhere for $k=1,2$. At $k=3$ it is one for **32 of 558** joins, all at 3,085,553. These are precisely the two ways of completing the required pair $2,10$ with any subset of the four other charts already present. The isolated base-12 factor at 1,524,181 supplies a control where the obstruction disappears on extension.

For every failure, `before` and `extra` specify the equations. The two `mod8` vectors solve them separately and reduce to the same `joint_mod4`. The dual for the sorted union uses the nonzero rows of the charts in order. It has $y^\top[C;D]=4v^\top$ after ordering the rows, with $v$ nonzero on the recorded parity. Thus **every** vector of that parity fails the simultaneous equations modulo eight. See the [five-row identity on loop 46](campaign11_rdic_fox.md#a-short-certificate-in-the-original-coordinates) for a hand check.

### Reusing a first observation

Split off unit pivots by integral operations while carrying the column transformation. Keep the remaining columns of that transformation and all residual rows. Transform an incoming chart on those columns, stack it with the residual, and restore the eliminated ones. After the unit block is cleared this is exactly the trailing block of the full stack. For a primitive identity block alone this specializes to restriction to the integral kernel. An arbitrary nonunit pivot cannot be cleared in this way.

Across the proper nonempty first maps there were 0, 1 and 26 residual rows respectively. All 558 updates agreed entry for entry with the full Smith result. The [measured totals](../artifacts/campaign11/rdic-seconds.json) were 1.572 s for fresh computations against 0.163 s setup plus 0.843 s for updates. This comparison shares each first map across its extensions and excludes flag construction. It is one run on a shared machine.

**Renew RDIC** for common lifts and reusable constraints. The [binary transport experiment](campaign11.md#2-lifting) gives a second setting with a genuine common-choice obstruction. No higher-power transport is inferred from those binary equations.

## H. Mixed scales, exact inverse data and repeated Gamma factors

Use $u=1$ for the [exact panel](../artifacts/campaign11/fox.json), with $u>0$ in the derivation. Put $e_i=v_2(d_i)$ for the nonzero invariant factors. Subtract the zero modes before Mellin transformation. For $L_u(v)=\mathbb E e^{-vT_u}$ the response is $G(t)=\sum_{e_i>0}L_u(te_i)$. The [proposal](campaign11_rdic_fox.md#4-fox-h-gives-a-representation-test-and-an-inverse) specifies the clock, the analytic strip, and the precise finite Fox H class under discussion.

### Two routes to the leading pole

Write $\rho=3u/16$. The [continued clock moment](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/campaign-code/theory365/clock-object/finite-foxh-pole-obstruction-proof-v1.md) has leading term $n!\rho^n/(w-n)^n$ at each positive integer $n$. On $0<\Re s<u/2$ the transform is
$$
 \Gamma(s)\mathbb E T_u^{-s}\sum_{e_i>0} e_i^{-s}.
$$
Continuing to $s=-n$, the change $w=-s$ contributes $(-1)^n$. The Gamma residue contributes $(-1)^n/n!$. The coefficient of $(s+n)^{-n-1}$ is therefore $\rho^n\sum_i e_i^n$. The two signs cancel. The positive integer moments themselves diverge.

Independently, the logarithmic part of $\Psi(v)$ in $L_u(v)=\exp(-u\Psi(v))$ is $H(v)\log v$ with $H(v)=(1-\cos\sqrt{3v/4})/2$. Multiply its truncated series repeatedly and extract $[t^n]\bigl(-uH(te)\bigr)^n/n!$. Lower log powers, including contributions from $\log e$, cannot enter. Multiplication by $(-1)^n n!$ converts this coefficient to the leading pole. Both calculations agree at all **42** tested entries, through $n=6$ on seven maps.

| Map | Zero modes | Positive modes, with multiplicity | Coefficients at $-1,-2$ |
|---|---:|---|---|
| Extended A | 19 | 2 | $3/8,\ 9/64$ |
| Extended B | 20 | None | $0,\ 0$ |
| Base 12 at 1,524,181 | 4 | 1 | $3/16,\ 9/256$ |
| Walsh 2 | 1 | 1 | $3/16,\ 9/256$ |
| Walsh 4 | 1 | 1, 1, 2 | $3/4,\ 27/128$ |
| Walsh 8 | 1 | $1^3,2^3,3$ | $9/4,\ 27/32$ |
| Walsh 16 | 1 | $1^4,2^6,3^4,4$ | $6,\ 45/16$ |

Powers in the positive-modes column denote repetition. The unscaled integer Walsh matrices were reduced directly and checked against tensor powers of $\operatorname{diag}(1,2)$. The continued response has unbounded pole order whenever a positive mode exists. A finite sum of finite Gamma quotients with the stated common-strip Mellin formulas has bounded pole order. This excludes the corresponding finite Fox H representation in $t$. At fixed $t$ the dependence on $u$ is still a finite exponential sum.

### Detecting a shared clock

Restore **all** modes for products. For a pair $(a,b)$ compare $L_u(t(a+b))$ with $L_u(ta)L_u(tb)$. Their coefficients of $t^n\log^n t$ coincide at every order by convolution. In units of $\pi\sqrt3/4$, the shared minus independent coefficient of $t^{n+1/2}\log^n t$ is
$$
 u(\sqrt a+\sqrt b-\sqrt{a+b})\frac{[-\rho(a+b)]^n}{n!}.
$$
Indeed the regular part of $\Psi$ starts with $(\pi\sqrt3/4)\sqrt v$. One half step can be taken from either factor. Two half steps at an integer order would cost a logarithm. This explains why the top integer coefficients agree even when the responses differ.

The archive groups the exact gaps by square-free radicand for $0\le n\le6$. Of 28 unordered pairs with repetition, 21 have two nontrivial inputs. Every one separates at the first half step. All seven pairs involving extended B agree. The smallest example is Walsh 2 against itself, with normalized gap $2-\sqrt2$ at $u=1$. At $(9,16)$ the individual normalized coefficients start at $-5$ and $-7$. Ordinary deterministic exponential masses multiply exactly. That control has no scale dependence to identify.

### Recovery with uncertain observations

Before reading any positions, fix $E=\lfloor\log_2 n\rfloor$ for Pascal row $n$. In the binary addition $j+(n-j)$ there can be no carry beyond the top bit of $n$. Thus the carry count $v_2\binom nj$ is at most $E$. Fix the rank $n+1$ for the integer searches. Use the following three inputs.

1. Supply $(-1)^k Z^{(k)}(0)$ for $1\le k\le E$. These are power sums.
2. Supply the leading Laurent coefficients through order $E$ and divide by $\rho^k$. For both moment inputs, apply the Lagrange basis of the nodes $0,\ldots,E$ to the moments, supplying the rank at order zero.
3. Interpolate the polynomial $\sum h_e q^e$ at $q=1/2,1/3,\ldots,1/(E+2)$. The coefficients are the counts directly.

All three recoveries agree. Enumerate every histogram of the fixed rank on that support and let $D$ be the smallest nonzero infinity distance from the exact observation vector to another candidate. The distances use each channel's own units, before any normalization.

| Row | $E$ | Counts in order $0,\ldots,E$ | Candidates | Derivative $D$ | Clock $D$ | Mass $D$ |
|---|---:|---|---:|---:|---:|---:|
| 11 | 3 | 8, 4, 0, 0 | 455 | 1 | $9/128$ | $1/4$ |
| 13 | 3 | 8, 4, 2, 0 | 680 | 1 | $9/128$ | $1/8$ |
| 16 | 4 | 2, 1, 2, 4, 8 | 5,985 | 1 | $9/128$ | $2/81$ |
| 19 | 4 | 8, 4, 8, 0, 0 | 10,626 | 1 | $729/16384$ | $56/625$ |

For intervals centred at the exact values, radius $D/2$ gives uniqueness. At radius $D$ the archive supplies a second consistent histogram. For example row 16's masses admit $(2,1,1,7,6)$ there. Moving the first coordinate more than $D$ above its support maximum excludes every histogram at that radius. For unknown perturbations bounded by $\epsilon$, uniqueness of the true histogram is guaranteed when $2\epsilon<D$ by the triangle inequality. These are local certificates with the specified rank and support. Observations in the archive are integers divided by `scale`.

Disclose the positions after solving. Each row has an explicit swap of unlike labels preserving all three inputs. On row 16, swapping positions zero and one exchanges valuations 0 and 4. The histogram alone cannot recover their assignment. Additional knowledge of the Pascal formula determines the labels independently.

**Cost of the data.** With supplied exponents, the straightforward derivative and mass inputs each take $O(rE)$ scalar operations by iterating powers or evaluating the histogram. For the clock, XI generates the exact highest log coefficients by truncated polynomial multiplication once per distinct mode, then sums them and applies the factorial conversion. The general formula also allows direct scaling of the power sums. This experiment uses exact synthetic inputs. It provides no numerical method or conditioning guarantee for extracting a pole from noisy samples of a function. The finite search visits $\binom{r+E}E$ histograms per channel.

### A finite compiler test

Compile eleven signed products of $\Gamma(ds)$ with $d=\pm1$ and the factor $z^{-s}$ on a fixed branch $L=\operatorname{Log}z$. A signed occurrence $(d,\sigma)$ contributes pole order $\sigma$, leading scalar $d^{-\sigma}$ and regular log jet
$$
 \sigma\left(-\gamma ds+\sum_{j=2}^6(-d)^j\zeta(j)s^j/j\right).
$$
Include $-Ls$ once. Work over rational polynomials in the displayed symbols. For pole order $r>0$ the residue is the regular coefficient of degree $r-1$. Order zero gives no residue. Examples include $-L-2\gamma$ for $\Gamma(s)^2 z^{-s}$, $L$ for $\Gamma(s)\Gamma(-s) z^{-s}$, and $-1$ for $\Gamma(s)^2 z^{-s}/\Gamma(-s)$. The exactly cancelling pair $\Gamma(-s)/\Gamma(-s)$ leaves the analytic branch factor.

Direct convolution and shared prefix evaluation agree on every regular coefficient through degree six with a third check that sums log jets and exponentiates once by the derivative recurrence. The shared program retains every factor occurrence. Reuse changes the cost of computing a prefix, never its multiplicity.

| Evaluation | Convolutions | Rational multiplications | Rational additions | Peak coefficient slots | Median ms |
|---|---:|---:|---:|---:|---:|
| Direct | 38 | 4,456 | 2,943 | 202 | 134.4 |
| Shared | 24 | 2,510 | 1,417 | 510 | 83.8 |

The ledger charges products and accumulations after building the four common input jets. Peak slots count these inputs, retained prefixes, live intermediates and the next completed jet, excluding the common output sink, scratch space and object overhead. The shared program retains thirteen prefixes. [Timings](../artifacts/campaign11/fox-seconds.json) alternate order with one warmup and fifteen measured runs per method. Exact arithmetic falls by **46.9%** at more than twice the live coefficient storage.

**Renew Fox H selectively.** Keep the half-order coupling test and try evicting prefixes after last use. Retain the bounded inverse as a regression control. Repeating histogram recovery from supplied Smith factors alone adds no information.
