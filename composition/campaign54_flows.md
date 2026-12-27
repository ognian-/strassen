# What changes when the spiral moves along the index list?

[Try the paths](campaign54_flows.html) · [Puncture theorem](campaign54_punctures.md) · [Geometric compression assessment](campaign54_compression.md) · [Code](liv_pilot/flows.py) · [Evidence](../artifacts/campaign54_pilot/flows.json) · [Independent checks](../test_flow_pilot.py)

**One choice of centre can move a loop past a marked point without changing the Fourier power at any frequency.** Conversely, two visits to exactly the same directed edges can have different ordered matrix products, even when their powers and all their winding numbers agree. A time mark carries a third kind of information.

This is a follow-up to the assessment during the pause in LIV. The [earlier frame experiment](campaign54_frames.md) used successive independent records. Returning from 2 to 1 after leaving 1 changed a prediction because the update retained the last heading. That walk retraces its edge. Its winding vanishes. The tests below use **given nondecreasing lists of indices**. The first example extends the length-three catalogue to five labels. The triple census stays inside the catalogue. No source was opened for a compression trial.

## One switch, with the entire list fixed

Let $S(0)=(0,0)$ and walk the [square spiral](campaign54_shells.md) east first, turning anticlockwise. Label the successive entries $i_0,\ldots,i_m$. Choose an earlier entry $p(t)<t$ to be the centre for entry $t$. Start at $z_0=0$ and use a fixed compass.

$$
 z_t=z_{p(t)}+S(i_t-i_{p(t)}).
$$

Draw straight segments **in chronological order** and close the polygon by the chord back to the start. The arrows from parents to children alone form a tree. The choice of chronological edges, closure and test points is part of the measurement.

Take $(1,2,14,28,29)$. Put 2 and 28 relative to 1. Put 29 relative to 28. Only the centre for 14 varies. Here $S(13)=(1,2)$ while $S(1)+S(12)=(3,2)$.

| Centre for 14 | Chronological path | Winding at $(3/2,1)$ | Winding at $(5/2,1)$ |
| --- | --- | ---: | ---: |
| Label 1 | $(0,0),(1,0),(1,2),(3,0),(4,0)$ | $-1$ | $0$ |
| Label 2 | $(0,0),(1,0),(3,2),(3,0),(4,0)$ | $0$ | $-1$ |

Both give parent radii $(1,2,3,1)$, chronological radii $(1,2,2,1)$, final heading east, signed area $-2$ and the same endpoint. Write the chronological steps as complex numbers $v_j$. The second list is the conjugate of the first in reverse order. Thus both have the same continuous-frequency power

$$
 P(\theta)=\left|\sum_{j=0}^{m-1}v_j e^{-ij\theta}\right|^2,\qquad
 C_h=\sum_{j=0}^{m-1-h}\bar v_j v_{j+h}.
$$

The complete lag list here is $(14,-2,2-4i,1)$. Equality of these integer pairs verifies equality at every frequency. This uses the familiar [one-dimensional Fourier ambiguity](https://num.math.uni-goettingen.de/plonka/pdfs/Beinert_Plonka.pdf#page=5). It also persists if one measures the two real coordinate powers separately.

**Four moves are minimal** for different paths with the same given strictly increasing list, endpoint and full $P$, under the fixed-compass rule. The first move is forced and nonzero. The last lag $\bar v_0 v_{m-1}$ gives the last move. With at most three moves the endpoint fixes everything else. This argument uses the complex planar power, including its odd part.

A shorter range of labels works at the price of an extra move. On $(1,2,4,5,11,12)$ place 4 relative to 1 or 2. Use parents 1, 4, 1, 11 respectively for entries 2, 5, 11, 12. The two paths pass through $(0,1),(1,1)$ or $(2,1),(3,1)$ between $(1,0)$ and $(2,0)$. Both have lags $(7,0,0,-2i,1)$. Winding at $(1,1/2)$ separates them.

### Where the information enters

* Changing origins while retaining the same physical points leaves the polygon unchanged after converting back to a common frame. A return of the coordinates need not reset a predictor.
* Following every intervening unit step of the original spiral in sorted order gives a fixed arc once the first and last labels are known. Any internal stops are timing marks.
* Restarting the spiral on a gap **generates a new point**. In general $S(a)+S(b)-S(a+b)$ is nonzero. The first example makes this difference $(2,0)$. With an agreed closure, winding is invariant under deformations avoiding the marked point. In the unpunctured plane every closed path contracts. Signed area is a geometric quantity that varies under deformation.

If the schedule is a public deterministic rule, it contributes no independent source bits. If the sender selects the schedule, these invariants can record that choice. A decoder who already knows the labels and only needs the labels can ignore the choice altogether.

## A spectral flow that reads the winding

Mark a point $p$ off the closed path. For each of its $L$ chronological edges, including any closing chord, take the signed crossing $b_j$ of a horizontal ray from $p$, upward positive, with half-open heights at vertices. Then $\sum b_j=w_p$, the winding number. See the [winding and Green formula notes](https://www.math.cmu.edu/~gautam/c/2026-269/notes/wnum.html) for the angle convention.

Build a cyclic shift on **visits** with unit weights $e^{i\phi b_j}$. Going once around multiplies a vector by $e^{i\phi w_p}$. The eigenvalues are

$$
 \exp\big(i(2\pi h+\phi w_p)/L\big),\qquad 0\le h<L .
$$

As $\phi$ goes from $0$ to $2\pi$ the signed count of eigenphases crossing a generic reference angle is exactly $w_p$. Equivalently the determinant winds $w_p$ times. This is the [finite-dimensional unitary spectral flow](https://www.degruyterbrill.com/document/doi/10.1515/9783111172477-001/pdf?licenseType=open-access#page=18). For the left test point above, one set of five phases moves clockwise one place and the other stays put. The ray coupling supplies spatial information absent from $P$.

For a Hermitian readout take $H=T+T^*$ with $T$ the weighted shift. In $\operatorname{tr}H^L$ the two full traversals contribute $2L\cos(\phi w_p)$. The rest is independent of $\phi$ by backtracking. The cosine loses orientation. Add a fixed $+\pi/2$ phase on one edge and differentiate at zero to obtain $-2L w_p$. This gives a signed first derivative even though a closed path of finite Hermitian matrices has zero net crossings of a fixed regular energy. The choice of operator and the reference phase matter.

## Exactly how many centre choices survive?

Repeat the triangle construction $k$ times, restarting at the last site of the previous block. Write $s_j=-1$ for the first centre of the block and $s_j=+1$ for the preceding site at the switch. With $r=2$ each block advances 28 labels. Only one block fits the initial 32 labels. The following family is a mathematical extension.

For every integer $r\ge2$ add offsets

$$
 0,\ 1,\ (2r-1)^2+2r,\ (4r-3)^2+2r-2,\ (4r-3)^2+2r-1
$$

to the initial label of a block. The third offset in order, counting zero first, lands one step left of the top right corner of ring $r$. The fourth lands on the positive horizontal axis. The square-spiral formula gives successive vertices, relative to the block start,

$$
 (0,0),\quad (1,0),\quad (r+s_j,r),\quad (2r-1,0),\quad (2r,0).
$$

Every schedule has twice-area $-2kr(r-1)$. Winding at $p_j=(2rj+(r+1)/2,r/2)$ is $(s_j-1)/2$. At that height the left edges of the two triangles have abscissae $r/2$ and $r/2+1$ relative to the block. The probe lies strictly between them and inside the first triangle. Other blocks miss it. These $k$ sites read all $k$ independent choices.

**The full Fourier power determines exactly the pair**

$$
 (s_0,\ldots,s_{k-1})\quad\text{and}\quad(-s_{k-1},\ldots,-s_0),
$$

with just one possibility when they coincide. Even the sum of the two coordinate powers suffices here. Thus a single winding query chosen after reading the spectrum resolves every remaining ambiguity.

### Proof and decoder

The vertical moves are known independently of $s$. Subtract their power from the sum of coordinate powers, which is $(P(\theta)+P(-\theta))/2$. Set $w=z^4$, $U(w)=\sum_{j=0}^{k-1}w^j$ and $Y(w)=\sum_j s_jw^j$. The horizontal step polynomial is

$$
 F(z)=A(z)U(w)+B(z)Y(w),\qquad
 A=1+(r-1)(z+z^2)+z^3,\quad B=z-z^2.
$$

Reverse coefficient lists at their declared lengths, writing $Y^R=w^{k-1}Y(1/w)$ and $F^R=z^{4k-1}F(1/z)$. Then $A$ is symmetric and $B$ antisymmetric. The measured Laurent polynomial, shifted by $4k-1$, gives $FF^R$. Compute

$$
 \frac{FF^R-A^2U^2}{B}=AU(Y-Y^R)-BYY^R .
$$

Degrees divisible by four give $U(Y-Y^R)$ directly. Degrees one modulo four then give $YY^R$. Division by $U$ is triangular. Now

$$
 (Y+Y^R)^2=(Y-Y^R)^2+4YY^R .
$$

The polynomial square root is unique up to sign, giving precisely $Y$ and $-Y^R$. Both have the same full complex power by conjugate reversal. The [decoder](liv_pilot/flows.py) divides coefficients, takes the square root starting at the first nonzero term and verifies both candidate lag lists. It never needs a list of the $2^k$ possible schedules.

### The sampling grid changes the price

An ordinary $4k$-point transform of the $4k$ steps aliases the lags. The unpadded powers are equivalent to the cyclic powers of the binary sign word. Indeed at $z^{4k}=1$ with $w\ne1$, $U(w)=0$, so only the known multiple $|B|^2|Y|^2$ remains. For $w=1$ the symmetric and antisymmetric horizontal terms are in quadrature. The vertical part is known and the full complex power also has no cross term with $Y$ there, since the vertical step polynomial is $rBU$. For each $w$ a fourth root with $B\ne0$ exists. In contrast, padding to at least $8k-1$ samples recovers all lags by ordinary Fourier inversion.

The table counts **installed binary winding sites** for the block family. A fixed menu must work simultaneously for all possible spectra. The decoder may query a site from that menu on demand.

| Observations already supplied | Odd $k$ | Even $k$ |
| --- | ---: | ---: |
| No spectral data | $k$ | $k$ |
| Full power | $1$ | $k/2$ |
| Unpadded power | $k$ | $k-1$ |

For full power and odd length the two candidates always disagree at the middle site. For even length any pair of reflected sites can be the sole disagreement, by choosing opposite signs everywhere else. One site per reflected pair is necessary and sufficient. After seeing the full data, compare the two candidate words and ask at any differing site. A singleton costs no query.

For unpadded power, two omitted sites allow moving a single positive sign between them by rotation. In odd length one omitted site suffices for ambiguity. Assign opposite signs on every pair reflected about it and apply reflection followed by sign reversal. In even length $k-1$ sites suffice because changing the last sign changes the squared sum of the signs, the other $k-1$ signs having nonzero sum.

For $k=8$ the 256 schedules give **136** full-power classes and **18** unpadded classes. The latter have up to 32 possibilities. Through $k=11$ the binary cyclic power agrees exactly up to cyclic shift, reflection and global sign. At $k=12$ four classes contain more than one such orbit. The [archive](../artifacts/campaign54_pilot/flows.json) supplies an explicit pair. The code checks the full geometry and fixed menus through eight and the reduced binary cyclic problem through twelve.

This compares conditional information. It charges neither a spectrum nor its measurement as free in a codec. For example, with $k$ uniform choices the full spectrum and the residual selector still have joint entropy $k$ bits.

## What the original 5,984 triples reveal

Give the decoder the outer labels $a,c$ and the two ordered gap radii $\|S(b-a)\|_\infty,\|S(c-b)\|_\infty$. Keep these public data identical across charts. Count distinguishable classes of $1\le a\le b\le c\le32$ after adding the observation at the head of each column.

| Placement | Public only | Endpoint | Twice-area | Endpoint and twice-area | Full power | Full winding field | Power and winding |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Fixed original sites, translated to start at zero | 2,022 | 2,022 | 5,007 | 5,007 | 5,776 | 5,919 | 5,956 |
| All positions relative to first label | 2,022 | 2,022 | 4,676 | 4,676 | 5,851 | 5,933 | **5,984** |
| Restart on each gap, fixed compass | 2,022 | 4,169 | 4,310 | **5,880** | 5,560 | 5,776 | 5,880 |
| Restart on each gap, inherited compass | 2,022 | 5,009 | 4,136 | 5,803 | 5,474 | 5,695 | 5,920 |

For the last row, rotate the next local east axis onto the dominant signed axis of the last physical step, breaking ties in favour of the **local** horizontal axis and carrying the heading on a repeat. This changes where points are placed. In every row a nondegenerate triangular winding field gives the triangle as its support, with the sign giving the order once the starting vertex is known. A collinear field vanishes almost everywhere. The full-field column is an information limit, with no bound assumed on the cost of reading it.

On $(1,2,5)$ and $(1,4,5)$, the first-centre chart gives twice-area $+1$ for both. Restarting on each gap gives east then north and north then east. Both end at $(1,1)$. Their twice-areas are $+1$ and $-1$. Thus changing the centre makes a previously ineffective observation separate two histories. Across the whole census the inherited compass gives the most endpoint classes but loses some distinctions after adding area.

### Five winding probes or one phase bit

In the fixed-compass moving chart, power leaves 424 pairs and 5,136 singletons. Winding splits 320 of those pairs. Conversely, adding power to winding gives 104 further classes. Which chart does best depends on what the instrument records. Relative to the **first** label, power and the full winding field together distinguish all 5,984 triples, even though its endpoint adds nothing.

Two small checks help interpret these counts.

* $(1,2,9)$ and $(1,6,9)$ give east–south and west–north. Their powers agree. The first winds clockwise around $(2/3,-1/3)$ and the second misses it.
* $(1,2,7),(1,4,7),(1,6,7)$ all have zero winding. The middle walk moves north twice with $C_1=1$. The other two go out and back with $C_1=-1$.

**Five fixed point locations are necessary and sufficient** to recover every distinction that winding can add to power in this moving chart. Use the following points divided by 64, in coordinates relative to the starting site.

$$
 (6,1),\ (4,7),\ (-1,6),\ (-7,5),\ (-6,1).
$$

The [integer crossing test](liv_pilot/flows.py) checks that all five miss all edges and that the class counts reach the full-field upper bound. For necessity, each row below gives an equal-power pair of opposite triangles. A point that separates a row must lie inside one of its two triangles. Modulo reversing the line through the origin, the five required angular intervals have disjoint interiors. Boundary points are inadmissible.

| Alternative middle indices for fixed outer labels | Two rays bounding the necessary directions, modulo a half turn |
| --- | --- |
| $(1,\{3,7\},10)$ | $(1,0)$ to $(1,1)$ |
| $(1,\{3,7\},8)$ | $(1,1)$ to $(0,1)$ |
| $(1,\{4,8\},9)$ | $(0,1)$ to $(-1,1)$ |
| $(1,\{5,9\},10)$ | $(-1,1)$ to $(-2,1)$ |
| $(1,\{2,6\},10)$ | $(-2,1)$ to $(-1,0)$ |

Once a power class is known, the reader can choose a single useful point for each nondegenerate pair. No number of such probes resolves the remaining 104 retracings. There is a cheaper alternative when a directional measurement is legal. The two paths in **every** power doublet on this board are negatives of one another. The sign of the first nonzero coordinate of the first step, taking horizontal before vertical, separates all 424 pairs. This is a fixed one-bit reader conditional on a doublet. Under a uniform census it would cost 848 supplementary bits in total after the power class is supplied.

The boundary matters. At label 33 the triples $(1,26,33)$ and $(1,32,33)$ have steps $(3-2i,-i)$ and $(2+3i,1)$ respectively. Their gap radii are $(3,1)$, both lag lists are $(14,2-3i)$ and both first horizontal components are positive. All five listed points give zero winding on both. Both finite rules already fail. [Inspect these pairs](campaign54_flows.html#triples). The following endpoint result has no board cutoff.

### A square-spiral inverse for any two gaps

Write $d=b-a$, $e=c-b$, $u=S(d)$, $v=S(e)$, $W=u+v$, $A=\det(u,v)$. Give the total $N=d+e$, ordered radii $r,s$, $W$ and $A$.

**These data determine the ordered gaps except for a nonzero antipodal pair.** In that case the two possible orders are the whole ambiguity. One bit suffices, and no function of the full velocity power or closed winding field distinguishes the two orders. On the 32-label board there are 5,776 singleton histories and 104 pairs. The possible unordered gap pairs are $(1,5),(2,6),(3,7),(4,8),(9,17),(10,18),(11,19)$, occurring at 26, 24, 22, 20, 6, 4 and 2 starts.

Here is a proof. When $W=0$, a positive ring has its antipodes $4r$ positions apart. The total fixes the smaller gap $(N-4r)/2$. The radius-zero pair has only one order. The two positive-radius orders give walks $u,-u$ and $-u,u$, each a retracing with the same power.

For $W\ne0$ take the line $\det(x,W)=A$. Both $u$ and $u-W=-v$ lie on it. If two distinct first steps are possible, the two points lie on the radius-$r$ square and their translates by $-W$ lie on the radius-$s$ square. If neither boundary contains a segment of the line, both pairs are full cross sections of the respective filled squares. Their lengths are equal. A strictly larger square gives a strictly longer section on that same line because it contains the smaller square in its interior. Equal squares force a bounded nonempty segment to agree with its translate by $-W$, impossible.

If the line lies along a side, any different radius either misses the line or cuts a longer segment than that side. Thus the remaining case has $r=s>0$ with parallel opposite sides. Rotate a quarter turn if necessary so $W=(0,h)$. A quarter turn advances each gap by $2r$ modulo the perimeter $8r$ after fixing the ring. In these coordinates write $u=(\tau r,y)$, $\tau=\pm1$ fixed by $A$, and $b_0=(2r-1)^2-1$. The sum $N'$ of the rotated addresses satisfies

$$
 N'\equiv 2b_0+6r+\tau(2y-h)\pmod{8r}.
$$

Indeed the right and left addresses are $b_0+r+y$ and $b_0+5r-y$ modulo $8r$ at height $y$. This includes the corner at the wrap. Since $-r\le y\le r$, the congruence determines at most one $y$. The [inverse](liv_pilot/flows.py) checks a bounded number of side intersections, handles this congruence, then verifies each proposed pair. Its running time in bit operations still depends on the label size.

### Which frequency samples see area?

For any number $m$ of chronological steps, the same twice-area with straight closure is

$$
 A_2=\sum_{s<t}\det(v_s,v_t)
    =\sum_{h=1}^{m-1}\Im C_h,\qquad
 P(\theta)-P(-\theta)=4\sum_{h=1}^{m-1}\Im C_h\sin(h\theta).
$$

The first equality follows by expanding the polygon sum. Concatenation adds the two areas and the determinant of their displacement vectors. This is the ordered second-degree term familiar from [path signatures](https://arxiv.org/abs/2002.02338) and a direct counterpart of the [ordered word calculations](route_words.py). For two moves one signed power difference at $\pi/2$ gives $4A_2$. Recording just the sum of the two real coordinate powers removes the odd part.

More generally, put $\theta_j=j\pi/m$. An exact linear readout uses $\lfloor m/2\rfloor$ paired measurements,

$$
 A_2=\frac{1}{2m}\sum_{\substack{1\le j<m\\j\ {\rm odd}}}
 \cot(\theta_j/2)\big[P(\theta_j)-P(-\theta_j)\big].
$$

To see this, expand the constant vector on $h=1,\ldots,m-1$ in the discrete sine basis. The sum of $\sin(h\theta_j)$ over $h$ is zero for even $j$ and $\cot(\theta_j/2)$ for odd $j$, by a geometric series. The inverse factor is $2/m$.

**No shorter fixed linear combination of these odd differences works at arbitrary chosen frequencies** for every list of $m$ moves with repeats. Place just two nonzero gaps, 1 and 3, at any desired lag. This forces the constant vector to be represented by the sampled sines. Since $\sin(h\theta)=\sin\theta\,U_{h-1}(\cos\theta)$ with $U_i$ the second-kind Chebyshev polynomials, such a representation is a quadrature formula through degree $m-2$. The displayed formula gives a reference measure with $\lfloor m/2\rfloor$ distinct nodes and strictly positive weights proportional to $\sin\theta_j\cot(\theta_j/2)$. With fewer nodes, the square of the polynomial vanishing at all proposed nodes has degree at most $m-2$, zero proposed value and positive reference value. This proves the bound, even for signed coefficients. It concerns a fixed linear reader, with no implication for unrestricted nonlinear decoding or arbitrary precision costs.

## Same winding everywhere, same power, different loop order

Now keep the rule fixed and change the supplied labels. Restart on every gap without rotating. Use each of the gaps 1, 3 and 6 exactly three times, giving east, north and southwest. The 1,680 resulting paths begin at label 1, end at 31, have unit gap radii, and return spatially to the origin. They extend the tuple length to ten.

| Given measurements | Classes |
| --- | ---: |
| Full complex velocity power | 856 |
| Counts of each directed spatial edge | 1,076 |
| Both | 1,652 |
| Both plus the matrix trace below | 1,658 |
| Power plus one time-referenced phase bit | 1,680 |

For example, compare the following two lists.

~~~text
1   2   3   9   15   18   19   22   28   31
1   2   8   9   12   13   19   25   28   31
~~~

Both have twice-area $-3$. They use each of the **same nine directed edges** once, so their currents, spatial graph, winding at every point off the edges and all additive spatial edge measurements agree. Their common velocity lags are

$$
 (12,-1-2i,-3-3i,-4+2i,3,2,-2-i,-1,i).
$$

Nevertheless the cyclic order differs. With spatial edges as the graph, none of these walks has an immediate reversal. Connected graphs have [free fundamental groups](https://pi.math.cornell.edu/~hatcher/AT/ATch1.pdf#page=64). The following measurement proves a difference even up to free homotopy on the graph. The claim uses the graph, without filling its faces.

### Scalar and matrix transport

Use the usual quaternion units $I,J,K$, with $IJ=K$ and $I^2=J^2=K^2=-1$. They act as complex two-by-two matrices with $I=\operatorname{diag}(i,-i)$, $J$ having rows $(0,1)$ and $(-1,0)$. Assign to the three forward steps

$$
 U_1=K,\qquad U_3=(1+J)/\sqrt2,\qquad U_6=(1+I)/\sqrt2.
$$

Assign inverse matrices on reversed edges. Multiply in chronological order, left to right. Inserting a backtrack does nothing. Changing base point on the loop or changing vertex frames conjugates the product, preserving its trace. This is [parallel transport on a graph](https://arxiv.org/pdf/1001.4028#page=3). For the two walks above the products, in coordinates $(1,I,J,K)$, are

$$
 (-4,4,4,-4)/8,\qquad (4,-4,4,-4)/8.
$$

Their matrix traces are $-1$ and $+1$. Every scalar assignment on the same spatial edges gives the same product on both walks, by commutativity. Thus dimension two is minimal for this separation by the trace of an edge transport. A simpler **different** observation also works here. Count pairs of consecutive east steps cyclically. There is one on the first walk and none on the second. This uses a pair of edges at a time.

The trace is visible spectrally. Put matrix weights on the nine chronological edges of a cycle of visits. Build the Hermitian adjacency $H$ using the adjoint weight for the reverse edge. For lengths below nine every closed walk cancels in backtracks. At length nine only the two full traversals contribute, so $\operatorname{tr}H^9=18\Re\operatorname{tr}(\prod U)$ gives $-18$ and $+18$. The [tests](../test_flow_pilot.py) multiply the two $18\times18$ matrices independently. The operator on the shared spatial graph itself would be identical for both inputs.

### What the remaining ambiguity costs

The combined edge and power data leave 1,624 singletons and 28 pairs. In 22 pairs a different visit to the origin serves as start, giving cyclic shifts. Every unmarked loop trace agrees. In the other six pairs the matrix trace separates the two orders. Cyclic east-east counts split the same six on this family. A fixed starting mark is necessary for that last distinction between repeated visits.

Even **without the edge counts**, the 856 power classes have 32 singletons and 824 pairs. On this finite family the only ambiguity is the involution $\rho$ reversing the steps and exchanging east with north. In complex coordinates this sends $v_t$ to $i\bar v_{8-t}$. For a low-cost time reference set

$$
 J_h=\sum_{t=0}^8(2t-8)^h\big(x_t-(-1)^h y_t\big),\qquad v_t=x_t+i y_t .
$$

These are real combinations of derivatives of the time-centred Fourier **amplitude** at zero. Each $J_h$ changes sign under $\rho$. Send the sign of the first nonzero term. Among the 824 pairs, 760 first separate at order one, 62 at two and two at three. The two candidates agree on which order is first, so that address costs no extra bit given the power class. On a singleton send nothing. One conditional worst-case bit is necessary and sufficient. The [archive](../artifacts/campaign54_pilot/flows.json) verifies the partition. No assertion about this ambiguity pattern at arbitrary length is needed.

For a size-independent contrast, each of the three gap words $(1,3,6),(3,6,1),(6,1,3)$ is a closed triangle based at zero. Concatenate $a,b,c$ copies in any order. Even the full directed edge counts leave exactly $(a+b+c)!/(a!b!c!)$ histories **within this family with those counts**. They have identical windings. The order can therefore require a growing supplement. The temporal power was not fixed in this counting argument.

The [puncture theorem](campaign54_punctures.md) goes further. In the 1,680-walk comparison every pair of different histories with identical edge counts can be separated using two points with the start retained. All 438 pairs still distinct as unbased loops require exactly three points per comparison. For $n$ copies of each step, $n\ge3$, exactly $6n^2-6$ fixed punctures preserve every ordered distinction. A family of triangular returns shows that no fixed Magnus degree suffices for arbitrary lengths.

## What to carry into a resumed campaign

A useful next test would vary the observation order in the [harmonic reader](campaign54_harmonics.md). Give one party periodic power, full power or only edge counts. Price the installed sites separately from the winding bit actually requested. Then erase one site and test which distinctions can be restored by a marked time sample or an ordered two-edge observation. Repeat in linear gap coordinates with the same public rule and state.

These are mathematical controls for the proposed line. The four-move example and the longer loop tests go beyond the short dictionary. They use noiseless integer measurements, a fixed spatial reference and known label conventions. Changing sampling, the closure or which party knows the centre schedule changes the task. They do not measure paid compression, physical acquisition costs, numerical stability or a held-out gain. Leave those obligations in the [assessment](campaign54_compression.md) if the line is adopted.
