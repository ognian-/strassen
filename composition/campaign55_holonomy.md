# LV scope pilot · Which moving spirals admit a periodic section?

[Paths](campaign54_flows.md) · [Piecewise RDIC](campaign29_piecewise.md) · [Branch transmission](campaign54_branchtransmission.md#an-actual-transmission-domain) · [Ray restrictions](campaign55_rays.md) · [Calculation](lv_pilot/holonomy.py) · [Archive](../artifacts/campaign55_pilot/holonomy.json) · [Tests](../test_lv_holonomy.py)

Two schedules on the **same 33 given entries** have equal Fourier power and equal directed edge counts in a periodic chart. Only one admits a nonzero parallel section of a specified rank-two local system. An eighth root exchanges the answers. A critical return near the integer Collatz cycle exchanges them again, even while the loop shrinks to a point. Below we specify which choices produce these effects.

## The first collision up to cyclic shift

Use the [LIV switches](campaign54_flows.md#one-switch-with-the-entire-list-fixed) with fixed axes. Start at label 1. In each block add label offsets $1,13,27,28$ to its initial label. Place each new entry relative to an earlier one by the spiral displacement for their index difference. At offset 13 choose the initial centre (A) or the first new centre (B). The local visits are
\[
 (0,0), (1,0), \begin{cases}(1,2)&A\\(3,2)&B\end{cases}, (3,0),(4,0).
\]
Start the next block at the last visit. After $k$ blocks close along the baseline and repeat. Distinguish the visits even at coincident sites.

Measure the full open velocity power by all lags $\sum_j\overline{v_j}v_{j+h}$ before closure. Also compare circular lags after adding the single closing step. Record directed physical edges on the cylinder $x\bmod 4$, retaining signed displacement and splitting the baseline return into unit edges for that ledger. Its counts are equivalent to the two letter counts since each letter has a private diagonal.

For $1\le k\le8$ the numbers of unordered equal open-power pairs with equal ledger are $0,0,0,1,0,6,0,27$. Circular powers agree too. Discard cyclic shifts and the counts become $0,0,0,0,0,0,0,8$. The eight survivors give just one unordered pair of necklaces, represented by
\[
 U=\mathrm{AAABBABB},\qquad V=\mathrm{AABAABBB}.
\]
This is an exhaustive finite result on this alphabet. Repeating either closed velocity sequence $m$ times preserves the comparison since each circular lag becomes $m$ times the corresponding single-period lag. Retaining absolute locations on the unwrapped plane changes the answer. In slot $j$ starting at zero, winding about $4j+3/2+i$ is $-1$ on A and zero on B. The point $4j+5/2+i$ reads B instead.

## Exact periodic compatibility

Puncture the cylinder at $P=3/2+i$ and $Q=5/2+i$. Glue across upward cuts by row transports
\[
 A=\begin{pmatrix}1&1\\0&1\end{pmatrix},\qquad
 B=\begin{pmatrix}0&-1\\1&0\end{pmatrix}
\]
respectively left to right, using inverses backwards and trivial transport along the baseline. This defines a local system since the cuts are disjoint with endpoints removed. The descending A diagonal crosses just the first cut at height $3/2$. The ascending B diagonal crosses just the second there. Thus the ordered products are
\[
 M=\begin{pmatrix}1&4\\0&1\end{pmatrix},\qquad
 L=\begin{pmatrix}-3&2\\-2&1\end{pmatrix}.
\]
Rank two is minimal for separating this pair by invertible linear **transport on the fixed physical chart**. Scalar edge products commute. A choice of unrelated transports per visit would have different information.

On the visit cycle, column residuals are $x_{j+1}-T_j^\top x_j$. Eliminate along a spanning path by unit pivots. Up to sign the last block is $F=(T^m-I)^\top$ after $m$ laps with single-lap product $T$. For every $m\ge1$ the integral Smith entries of this block are

| Word | Odd $m$ | Even $m$ |
| --- | --- | --- |
| $U$ | $4m,0$ | $4m,0$ |
| $V$ | $2,2$ | $2m,0$ |

Indeed $(M-I)^2=(L+I)^2=0$, so $M^m=I+4mE_{12}$ and $L^m=(-1)^m(I-m(L+I))$. In the odd second case the determinant is four and the entries have gcd two. Even laps erase the complex dimension difference while retaining different integral torsion in the graph cokernels.

Now put the [LIV coefficient complex](campaign54_branchtransmission.md#an-actual-transmission-domain) at each visit over $\mathbb C$,
\[
 \mathbb C^3\xrightarrow{J}\mathbb C^4\xrightarrow{S}\mathbb C,\qquad
 J=\begin{pmatrix}-1&1&-1\\-1&-3&3\\2&0&0\\-1&1&-1\end{pmatrix},
 \qquad S=(-1,0,0,1).
\]
The ranks are two and one, $SJ=0$ and the cohomology dimensions are $(1,1,0)$. Transport acts on a separate rank-two coefficient so intertwines both maps. After contraction the total differential in degree $j$ is
\[
 (a,b)\longmapsto (d a,(-1)^j F a+d b),
\]
with identity tensor factors understood and $b$ one vertical degree lower than $a$. The square vanishes by commutation. Splitting each finite vector complex into cohomology and contractible pairs gives total dimensions $(q,2q,q,0)$ where $q=\dim\ker F=\dim\operatorname{coker}F$. Direct matrix ranks check both signs at one and two laps. This constructs a finite cellular model. Identifying a continuous RDIC realization would require trace domains, transmission and chain maps inducing these same groups. The Smith table concerns the graph alone.

## A branch choice, a wave control and a singularity test

Use the periodic holomorphic function
\[
 g(z)=1-\exp(-2\pi i(z-P)/4).
\]
Its simple zeros in the plane are $P+4j$. On the baseline the exponential has modulus $e^{-\pi/2}<1$. By the argument principle on the closed lifted path, the winding of $g$ about zero is minus the number of A blocks. Hence continuation of $g^\alpha$ on either word contributes $\chi=e^{-8\pi i\alpha}$ per lap. Radial powers $|g|^\alpha$ using the real logarithm have trivial monodromy, as do the [positive-label waves](campaign55_waves.md) $n^{i\gamma}$.

Replace $T$ by $\chi T$ in the complex model. For $U$ compatibility has dimension one precisely when $\chi^m=1$. For $V$ it requires $(-\chi)^m=1$. Otherwise the dimension is zero. In particular $\alpha=1/8$ exchanges the odd-lap results.

### Can passage to a total dimension lose this distinction?

Yes. The same eighth root can act just on the degree-one class. Define
\[
 e=(0,1,0,0)^\top,\qquad f=(3,1,2,0),\qquad \Pi=ef,\qquad
 R(t)=I_4+(t-1)\Pi .
\]
Then $fe=1$, $fJ=0$ and $Se=0$. Hence $R(t)R(s)=R(ts)$, $R(t)J=J$ and $SR(t)=S$. With identities in degrees zero and two this gives an invertible chain map for $t\ne0$. Its action on $H^1$ is multiplication by $t$ since $e$ is closed and $f$ witnesses that it is nonexact.

At each crossing of the first cut append $R(\exp(-2\pi i/8))$ to the coefficient transport, so four crossings give $R(-1)$. Now the two vertical cohomology groups see single-lap products $\chi T$ and $-\chi T$. If their $m$-lap fixed dimensions are $q_0,q_1$, total cohomology has dimensions
\[
 (q_0,q_0+q_1,q_1,0).
\]
Indeed the projected line splits off as a subcomplex and the complement has cohomology only in degree zero. With $\chi=1$ and odd $m$ this gives **$(1,1,0,0)$ versus $(0,1,1,0)$**. Both have total dimension two. Even the combined local characteristic polynomial on vertical cohomology agrees, namely $(x^2-1)^2$. Retaining the degree of the periodic obstruction recovers the difference. Direct checks use the residual $((\chi T)^m)^\top\otimes R((-1)^m)-I$ in degree one, with transpose taken after the power.

### Frequency and singularity controls

For $\alpha=1/2+i\gamma$ and real $\gamma\ne0$, $\chi=e^{8\pi\gamma}$ and both complexes are acyclic. The normalized difference of the one-lap determinants $\det(I-\chi L)$ and $\det(I-\chi M)$ is
\[
 \frac{(1+\chi)^2-(1-\chi)^2}{(1+\chi)^2+(1-\chi)^2}
 =\operatorname{sech}(8\pi\gamma)<2e^{-8\pi|\gamma|}.
\]
This nonunitary continuation suppresses contrast at both high zero ordinates and high control frequencies. The formula applies to every real frequency and detects no special zeta condition.

Near resonance, vary the multiplier by $1+u$. For $T=M,-L,I$ the determinant of $(1+u)T-I$ is always $u^2$. The first two pencils have a unit entry over $\mathbb C[[u]]$, hence Smith entries $(1,u^2)$. The identity gives $(u,u)$. Modulo $u^N$ the kernel dimensions are $\min(N,2)$ versus two. A nonzero compatible vector in the first two cases lifts modulo $u^2$ and fails modulo $u^3$. For the identity it fails already modulo $u^2$. A geometric control comes from [LIV's nine-gap loops](campaign54_flows.md#scalar-and-matrix-transport) `116631363` and `161316633`. Their quaternion transports cube to $I,-I$ respectively and a sign twist on the latter gives the same identity. This comparison uses their original transport and a scalar variation on the visit cycle. It realizes the [singular descent](campaign54_cohomology.md) distinction between determinant order and surviving sections.

## A dynamical test on the whole path

Keep the matrix cuts fixed. Feed only the scalar coordinate $w=g(z)/2000$ into the return
\[
 H_c(w)=F_c(F_c(1+w))-1,\qquad
 F_c(z)=z+\tfrac14-(z/2+\tfrac14)\cos(\pi z)+c\sin(\pi z).
\]
These [interpolations](campaign53_fractal.md#4-which-pictures-survive-a-change-of-interpolation) agree on the shortcut integer rule and its $1\leftrightarrow2$ cycle. The chosen scaling puts the actual path in $0<|w|<1/100$ since $|g|\le1+e^{\pi/2}$. The following degrees hold at **every iterate**.

| $c$ | Leading return | Winding after $r$ returns | Eighth-root twist |
| --- | --- | --- | --- |
| $0$ | $3w/4$ | $-4$ | $-1$ |
| $3/(2\pi)$ | $-3\pi^2 w^2/4$ | $-4\cdot2^r$ | $+1$ for $r\ge1$ |

For the bounds put $v=F_c(1+w)-2$. At $|t|\le1/50$, $\cosh(\pi|t|)<6/5$ bounds the power series tails of $1-\cos\pi t$, $\cos\pi t-1+\pi^2t^2/2$ and $\sin(\pi t)/\pi-t$ respectively by $6|t|^2,5|t|^4,2|t|^3$. For $c=0$ these yield
\[
 |v-3w/2|\le6|w|^2,\quad |H_0-v/2|\le8|v|^2,\quad
 |H_0-3w/4|<25|w|^2 .
\]
For the critical choice they yield
\[
 |v+3\pi^2 w^2/8|\le6|w|^3,\quad |v|<4|w|^2,\quad
 |H_c-2v|\le8|v|^2,\quad |H_c|<12|w|^2 .
\]
Both first steps stay inside $|v|\le1/50$. Each return strictly decreases modulus and each leading term dominates its error on the punctured disc. Straight homotopy to the leading terms proves the claimed winding rule by iteration.

As quadratic Julia controls, $w\mapsto 3w/4+w^2$ and $w\mapsto w^2$ have the same two degree laws there. The former is $z^2+15/64$ in coordinates centred at $3/8$. Thus even inside attracting basins the scalar branch can detect criticality. This complements the [phase-dependent Julia test](campaign55_julia.md) with a different clock, one return applied pointwise to the full loop. No assertion about global Julia geometry or new integer trajectories follows.

## What to test in both directions

The physical paths supply equal-power inputs with different graded RDIC compatibility, including a control where the determinant misses the lifting obstruction. In reverse, the compatibility test distinguishes critical and regular interpolation even with the integer orbit and attracting behavior fixed. Next vary the mark within each face and carry its winding and the transmission maps through a subdivision. Require conjugate monodromy before identifying two descriptions. Then test the same collision on an independently specified transmission domain that does not split into the two displayed invariant subcomplexes.

Reproduce with `python -B -m composition.lv_pilot.holonomy` and `python -B -m unittest test_lv_holonomy`. The latter also constructs the uncontracted 66 by 66 residual from rational cut intersections.
