# Buying both a displacement class and its rotation

[Design](fiftyseven/logturns.md) · [LVI spectra](campaign56_layersignals.md) · [Uniform upper bounds](fiftyseven/logturns.py) · [Five-observer exclusion](fiftyseven/fivelogs.py) · [Adaptive and addressed comparisons](fiftyseven/mirrorlog.py) · [Tests](../test_composition57_logturns.py)

On the ten supplied layers a hidden displacement distribution is one of 35 classes from 45 unordered pairs. Its rotation is any real angle. One purchase is the real log sum over **all** displacements at radius $r=1/16$, with an observer offset of our choice. Origins are set exactly. At precision $b$ each answer can err independently by any amount up to $2^{-b}$ in natural-log units. Require the exact class and rotation within $2^{-32}$ turns. With exact answers require the exact rotation.

| Allowed absolute error | Minimum fixed purchases | Minimum adaptive purchases |
|---|---:|---:|
| Zero | 3 | 2 |
| $2^{-43}$ | 3 | 3 |
| $2^{-42}$ | 6 | 3 |
| $2^{-41}$ or larger | impossible | impossible |

For $b>43$ the fixed minimum remains three. The two exact adaptive observations use a choice among possible second origins. The table leaves open the first finite precision at which that price can be attained. These prices concern real logs. A complex first harmonic alone calibrates rotation because every first coefficient is one. Even a complete relative spectrum does not distinguish the original three pairings of four different labels.

## Uniform control

Write $t$ in radians, $A_k=C_m(k)C_n(k)$ with the real character sums from LVI, and rescale an answer by $-16$,
\[
 F_A(t)=\sum_{k\ge1} A_k r^{k-1}\cos(kt)/k.
\]
Write $F_A(t)=f_A(\cos t)$. The coefficient bound $|A_k|\le k^2$ follows by bounding each of the two single-layer sums by $k$. On these 35 rows
\[
 |f_A'-1|<0.18,\qquad
 |F_A(t)-\cos t-A_2\cos(2t)/32|<0.0054 .
\]
Use $|\sin kt|\le k|\sin t|$, sum through 24 and bound every omitted sum involving powers through $k^4$ by $8\cdot25^4r^{24}/7$. The same first bound gives $|F_A''|<1.18$. Two histories are confusable at a given panel exactly when their rescaled outputs differ by at most $\eta=2^{5-b}$ on each channel. Taking midpoints supplies a common report. For adaptive tests the reports must also generate the same choices along the way.

For a fixed class, two origin offsets separated by $d$ have
\[
 \max(|\sin u|,|\sin(u+d)|)\ge R=\min(|\sin(d/2)|,|\cos(d/2)|)
\]
by summing squares. Hence for the shortest angular difference $h$ between two compatible phases,
$0.8 R\cdot 2|\sin(h/2)|\le\eta$. With $R>0.16$ this gives error at most $\eta/(4\cdot0.8R)$ turns by choosing **any** compatible phase. This is less than $2^{-32}$ already at $b=42$. We use at least one such pair in every bounded-error construction. No grid restriction on the unknown rotation is used.

## Why two exact fixed origins fail

Take $A=(6,10), B=(6,55)$. Their second coefficients are $1,-1$. Both have $|A_k|,|B_k|\le k$ because only 2 can repeat and its local factor has modulus one. In either row the terms after the first have total magnitude at most $1/32+r^2/(1-r)<0.036$. For the difference the term $r(2u^2-1)$, $u=\cos t$, has error at most $2r^2/(1-r)$.

Fold the spacing to $\alpha\in[0,\pi]$. At 0 and $\pi$ there is already reflection ambiguity. Otherwise the two outputs on one row trace the boundary of the ellipse $(\cos t,\cos(t+\alpha))$ with the strictly increasing coordinate change $f$ on both axes. If $\cos(\alpha/2)\ge1/20$, both disks contain $(0,0)$ in their interiors. Indeed the diagonal of the original ellipse ranges from $-\cos(\alpha/2)$ to $\cos(\alpha/2)$, and each zero of $f$ lies strictly inside that range. The horizontal extrema for $A$ are **both** to the right of those for $B$, by the second-coefficient bound at $u=\pm1$. Neither disk contains the other. The simple closed boundaries therefore meet.

Otherwise $\cos\alpha<-0.995$, $\sin\alpha<0.1$. For $0\le u\le0.9$ match the first reading by $v=f_B^{-1}(f_A(u))$, well defined and continuous with $|v-u|\le0.09$ by the bounds above. Take the negative-angle branch, giving second cosines $D(w)=w\cos\alpha+\sqrt{1-w^2}\sin\alpha$. This is decreasing on $[-0.09,0.99]$. At $u=0$ we have $v<u$ and $f_A(D(u))<f_B(D(u))$. At $u=0.9$ we have $v>u$ and the opposite inequality since $D(u)<-0.85$. The difference $f_A(D(u))-f_B(D(v))$ changes sign. This proves a collision at **every** fixed spacing.

With one exact report there are at most 70 candidates, by strict monotonicity on cosines. Every two distinct candidates give different real analytic functions of the next origin. Equality as functions would first identify the phase by the first coefficient, then all coefficients and hence the class. Avoid the finite union of their zero sets on the circle. This attains two purchases adaptively. A single real reading always loses reflection.

## Fixed designs and an interval proof for all phases

The following lists give offsets in turns.

* Use $(0,1,2)/38$ at 43 bits.
* Use $(0,35,105,589,71,624)/660$ at 42 bits.

For a pair of rows orient the first differing harmonic $j$ so that $a=(A_j-B_j)r^{j-1}/j>0$. Set $U_k=(A_k-B_k)r^{k-1}/(ka)$ and $V_k=-(A_k+B_k)r^{k-1}/2$. Write $\lambda=h/a$ with $h$ the shortest signed angular difference. At midpoint $t$ including the chosen observer offset, the normalized difference is exactly
\[
 G(t,\lambda)=
  \sum U_k\cos(kt)\cos(kh/2)
  +\lambda\sum V_k\sin(kt)\operatorname{sinc}(kh/2),
 \qquad \operatorname{sinc}(0)=1.
\]
Here $9r^{10}\le a\le r$, $\sum|U_k|\le1.13$ and $j\in\{2,3,5,7,11\}$. For $j=11$ the leading coefficient is 1 and the rest have sum of absolute values less than $0.001$. Those three comparisons are $(6,10)$ against $(33,55)$, $(6,14)$ against $(33,77)$ and $(10,14)$ against $(55,77)$. This also proves impossibility at 41 bits for any number of readings, even adaptive. At equal phase the difference is bounded by $1.001\cdot9r^{10}<2^{5-41}$ at every possible origin.

If all readings meet the error threshold, compare the phases on a common row, paying at most $1.13a$ for changing row. Thus $2|\sin(h/2)|\le(1.13a+\eta)/(0.8R)<0.56$. This gives $|h|<0.6$ and $|\lambda|<18$ by $2|\sin(h/2)|\ge0.985|h|$ and $\eta/a\le8/9$.

On each of $w$ equal arcs use the midpoint to evaluate $u=\sum_{k\le j+1} U_k\cos(kt)$ and $v=\sum_{k\le3} V_k\sin(kt)$. If $|\lambda|\le z$ the necessary inequalities are
\[
 |u+\lambda v|\le E+|\lambda|H,\qquad
 E=\eta/a+\sum_{k>j+1}|U_k|+
 \frac{\pi}{w}\sum_{k\le j+1} k|U_k|+
 \frac{a^2z^2}{8}\sum k^2|U_k|
\]
with $H$ given by the same three sums using $V$, cutoff 3, denominator 24 and no $\eta/a$. These are the elementary bounds on $1-\cos x$ and $1-\operatorname{sinc}x$. Intersect the two affine half-lines per reading for each sign. Update $z$ with an outward upper bound and repeat, subdividing the arc if needed. Pool comparisons with exactly the same retained coefficient lists using upper bounds for every discarded quantity. There are 29 groups. The [archive](../artifacts/campaign57/logturns.json) records the width counts covering the entire circle in each. The two proofs use 2,379 and 2,450 terminal arcs across the groups, down to $1/1024$ and $1/8192$ of a turn respectively.

All these tests use integers and rationals. A sine value is evaluated after centering in $[-\pi,\pi]$, with $\pi$ bracketed by the alternating sums for $16\arctan(1/5)-4\arctan(1/239)$ (the tangent addition law). Scale by $10^{30}$, sum through degree 39 and divide out to $S=10^{10}$. The Taylor remainder is at most $\pi^{41}/41!$. The initial argument error is below $2\cdot10^{-30}$ and each recurrence step loses at most one unit of the high scale. The first multiplier is less than 1.65, the rest less than one, so even 1,000 high-scale units and the remainder give less than one final unit. Include the last rounding for an error below $2/S$. The coefficient truncations, products and final division are covered by $(5k+10)/S$ for a list through $k$, using the bounds on total absolute coefficients. All interval comparisons round outwards.

## Why a fifth fixed purchase still fails at 42 bits

A single adversarial comparison suffices. Use $(33,55)$ against $(6,10)$, $a=9r^{10}$. Fix the first origin at zero by rotation. The [finite exclusion](fiftyseven/fivelogs.py) covers **all** real settings of the other four. At midpoint angles $2\pi k/704$ try 17 prescribed values of $\lambda$ including zero and both signs through 1.3. We seek one pair of phases that works on the whole proposed panel. For these choices use
\[
 G_0(t,\lambda)=\cos(11t)-\lambda\bigl(\sin t+\sin(2t)/16-2\sin(3t)/256\bigr).
\]
The same series bounds give an error below $0.0004$ including sine rounding. Keep a test at a reading if $|G_0|<0.8879$. For an origin interval of length $1/1408$ turn add $(11+1.2|\lambda|)\pi/1408$ to the center magnitude before testing. The resulting bit certifies $|G|<8/9$ throughout, enough to hide this comparison.

There are 8,070 tests good at the anchor. For each of 1,408 origin intervals store which of these remain good. Intersect the two children for every coarser interval. Start with the four other positions in any ordered-with-repetition choice of 44 coarse cells after sorting. A common bit closes the entire box, since the *same* two histories fit in every coordinate. Otherwise refine each cell. The [record](../artifacts/campaign57/fivelogs.json) gives the full tree.

| Cells per angle | Boxes tested | With no common witness yet |
|---:|---:|---:|
|44|178,365|14,336|
|88|229,376|40,700|
|176|651,200|12,205|
|352|195,280|924|
|704|14,784|80|
|1,408|1,280|0|

Padding with repeats covers any smaller fixed panel. This exclusion is independent of how the six successful offsets were selected. The search for good offsets used sampled numerical scores before the rational verification.

## A third location chosen after two reports

Take the first two offsets at zero and a quarter turn. On each rescaled observation clip to the range of $u\mapsto u+(2u^2-1)/32$ for $-1\le u\le1$ and invert. Treat the results as estimates of $\cos t,-\sin t$. Use their direction to estimate the angle, then set the third origin to **subtract that estimate**. This assumes the second coefficient is $+1$ at the estimation stage. It really is $+1$ on both sides of every closest pair.

The inverse has Lipschitz constant $8/7$. For either history consistent with the first two reports its coordinate error is at most $(0.0054+\eta/2+r)8/7$, with $r$ omitted on the closest comparisons. The resulting angular error is below $0.115$ radians in general, $0.01$ on the closest comparisons, by bounding the Euclidean error by the sine of the claimed angle. The midpoint satisfies the same bound $D$. Using $R\ge0.707$ above gives $|\lambda|\le2.1$ for $j\le7$, and $3.6$ at $j=11$. At the new location the first term of $G$ is at least $(1-j^2D^2/2)(1-j^2h^2/8)$. The rest of the cosine series costs at most $0.13$ or $0.001$, and the sine series at most $1.2|\lambda|D$. The resulting lower bounds are above $0.25$ on the earlier differences (required threshold at most $1/8192$) and $0.949$ on the closest ones (required $8/9$). This proves the adaptive upper bound at 42 bits.

For the converse work even at 43 bits, again on the first closest pair. Let $s=\pi/22$ and issue as first report the mean of the two rescaled values at $s$. Both orientations $\pm s$ are possible. Even after displacing the two sources by $+a\lambda/2,-a\lambda/2$ about either center, this report remains possible for every $|\lambda|\le2.65$. The leading cosine vanishes, and the two absolute angular speeds there are below $0.16335$. Including curvature, $0.001+2.65(0.16335+1.18\cdot2.65a/2)<4/9$.

Let $\delta\in[0,\pi/2]$ be the distance of the requested second offset to the nearest multiple of $\pi$. Choose the still possible orientation with larger absolute sine at the second reading, giving $\sin(s+\delta)$. The normalized leading difference now has magnitude $|\sin(11\delta)|$. At $\lambda=0$ the rest costs less than $0.001$. As $\lambda$ varies the signed difference changes with derivative the mean of the two angular derivatives there. Its magnitude is at least $0.82\sin(s+\delta)-1.18\cdot2.65a/2$ and it keeps its sign. The [rational check](../artifacts/campaign57/mirrorlog.json) proves
\[
 |\sin(11\delta)|<0.44+0.82\cdot2.65\sin(s+\delta).
\]
Use intervals of width $0.01$ through $0.13$, bounding the sine from below through degree three on the right and above through degree five on the left. From $0.12$ to $\pi/2$ the lower endpoint sine or $\cos s$ suffices. Thus some allowed $\lambda$ brings the second difference within $4/9$ as well. The first report has stayed fixed throughout. This gives a valid adversarial transcript for any adaptive two-reading rule.

## What the log sum has already forgotten

The two configurations $6$ observing $35$ and $21$ observing $10$ both give all 48 points of $E_{210}$ exactly once as $d=x-y$. Keep a single bit of the source address, $x<1/2$, and count the joint event with $d<1/2$ on the actual records.

| Configuration | Both true | Source only | Displacement only | Neither |
|---|---:|---:|---:|---:|
| $6,35$ | 12 | 12 | 12 | 12 |
| $21,10$ | 14 | 10 | 10 | 14 |

Each margin is balanced. One address bit and one joint count suffice. With no source distinction available the entire displacement spectrum agrees, including every rotation and attenuation. This is sharp in retained source bins. Now add one independent point of layer $E_h$ to $d$, for every $h\mid210$. All sixteen full displacement distributions still agree across the two configurations. The one-bit-by-one-bit count separates fourteen. The two failures are $h=3,6$, with 24 in every cell. Keeping the same source bit and the complete displaced date instead separates **all sixteen**. In fact convolution with any one of these supplied square-free layers is invertible over the rationals on the clock since every character multiplier is a product of nonzero factors.

Deleting a name while retaining an individual value has a different effect. One unit-radius log at any individual source on the first side is zero. On the second side there are six values up to reflection and none is zero, by exact cyclotomic reduction. Thus the value alone, once acquired, still distinguishes these two cases. Summing over the source destroys that distinction. On the separate $6,10$ control the displacements are $E_{15}$, and $\Phi_{15}(1)=\Phi_{15}(-1)=1$ verifies the unit-radius tie between zero and half a turn. These are finite incidence statements. They make no statistical claim about the [blind wave test](campaign56_waveblind.md).
