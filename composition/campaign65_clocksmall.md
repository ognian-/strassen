# The first two caps with a hidden positive start

[Clock comparison](campaign65_clock.md) · [Initial lower bound](campaign64_clock.md#the-exact-initial-price)

**Before the small-cap checks.** I expect six readings to settle cap two at both small primes by restricting the exceptional slots of the two lower supporting lines, then checking agreements against the actual return ratios. Five at cap one poses a different problem. Three common positive readings need not pin a valuation slope. Test whether a real comparison of the quadratic interpolant's first and second coefficients separates adjacent prime powers uniformly. In the zero-noise-parameter limit the onset sequence after division by the small parameter is quadratic. This predicts a relation between its first and second differences that eliminates time. Check unequal gaps and the earliest and very late times before using it as a decision rule.

**Both small caps attain the lower bound.** Hence for **every** $H\ge0$ and every fixed known prime $p$, the price at stride one of determining $h$ and $s=p^{-a}$ with a hidden positive start, unknown common nonzero gain and one arbitrary wrong value is exactly **$H+4$**. The [main proof](campaign65_clock.md) handles $H\ge3$, the one-exponential case $H=0$ and most of $H=2$. Here three arbitrary common positive positions in five determine $s$ at depth one. The key measurement comes from the degenerate quadratic limit. Four in six suffice for the positive depths at cap two by a separate combination of arithmetic and real tests.

[Exact verifier](sixtyfive/clocksmall.py) · [Certificate](../artifacts/campaign65/clocksmall.json) · [Physical walk and interpolation controls](../test_composition65_clocksmall.py)

Throughout compare two proposed honest sequences differing in at most two places. Gains cancel in ratios. The exponential alternative at depth zero cannot meet a positive depth on three positive entries by strict log concavity. Two exponentials agreeing at two positions have the same $s$. If both sequences have the same positive initial zero count, use the [synchronized comparison](campaign64_clock.md#the-exact-initial-price). If at most one sequence begins with zeros, the zeros use up discrepancies. There are still at least $H+2$ common positive slots in the whole comparison. Once the depth and $s$ agree, the [strict ratio test](campaign65_clock.md#recovering-the-unknown-stride-and-delay) identifies the positive-depth delay and gain. This is a minimum-distance argument. For a terminating exact decoder one can enumerate all positive starts, depths and prime-power parameters and test a gain from each putative honest nonzero slot until the first explanation with at most one discrepancy. The guarantee of a legal input matters for this implementation.

## Depth one from three unevenly spaced samples

Use $c_i=D_{2+i}/s$ and $R_i=c_i/c_{i-1}$ before gain. At depth one write
\[
  L=1+r,\qquad s=r^2/L,\qquad M=1+r+r^2 .
\]
Thus $L$ is the larger squared loop eigenvalue. From the two loop eigenvalues and the tree, or the [generating function](campaign63_rootlaw.md),
\[
 D_n=\frac{L^{2n+1}+1-(2+r)M^n}{(2+r)L^n},\qquad
 D_{n+2}=(2+s)D_{n+1}-D_n+s(1+s)^n,\qquad D_0=D_1=0 .
\]
In particular $D_n/s\to\binom n2$ at fixed $n$ as $s\to0$. For three positive entries at $n,n+b,n+b+d$ with $b,d\ge1,\ b+d\le4$, interpolate by a quadratic in the position about the **middle** time. Write its value, first and second derivatives there as $y,q,c$. For the limiting data $y=\binom{n+b}2,\ q=n+b-1/2,\ c=1$. They give the conic
\[
                     f=2yc+c^2/4-q^2=0 .
\]
For the actual data the displacement from that conic measures the hidden $s$. Define $g=(y+\alpha q+\beta c)^2$. The following strict bounds hold for $n\ge2$ and $0<r\le u/v$, using the real sequence before gain.
\[
                 \frac45 s g < f < \frac{4P}5 s g .
\]

| $b,d$ | $6\alpha$ | $6\beta$ | $u/v$ | $P$ |
|---|---:|---:|---:|---:|
| 1,1 | 0 | 0 | 4/5 | 2 |
| 1,2 | 2 | 0 | 4/5 | 2 |
| 1,3 | 4 | 0 | 4/5 | 2 |
| 2,1 | −2 | 0 | 4/5 | 2 |
| 2,2 | −1 | 0 | 4/5 | 2 |
| 3,1 | −5 | 0 | 13/20 | 2 |
| 3,1 | −6 | 1 | 4/5 | 3 |

In particular $g\ne0$. The observed $f/g$ is gain independent even with complex gain. Since $s$ increases with $r$, the two bounds on $r$ include respectively all $s\le1/3$ and all $s\le1/4$. For $(3,1)$ at $p=3$ use the last row, otherwise use the $P=2$ rows for $s\le1/3$. Distinct powers of the same prime have ratios at least $P$, so these open intervals separate them.

### Reproducing the uniform inequalities

This finite sign certificate proves the bounds also at arbitrarily late times. For $n=2+j$ multiply all three values by the same positive factor $(2+r)L^{n+b+d}$. The entry at offset $i=0,b,b+d$ becomes
\[
        L^{b+d-i}\big(1-(2+r)M^{i+2} M^j + L^{2i+5}(L^2)^j\big).
\]
Call the entries $x,y,z$. For $N=bd(b+d)$ compute
\[
 Nq=b^2(z-y)-d^2(x-y),\qquad Nc=2(b(z-y)+d(x-y)).
\]
Form the two integer expressions
\[
 144 N^2(5Lf-4r^2g), \qquad 144 N^2(4Pr^2g-5Lf).
\]
Each gives a sequence $S_j$ which is a sum of six geometric terms with bases, in order,
\[
                 1,\ M,\ L^2,\ M^2,\ ML^2,\ L^4 .
\]
Start with this sequence. Record its term at $j=0$ and replace it by $(E-\lambda)S$, where $E$ advances one step and $\lambda$ is the next base in the list. Do this six times, leaving zero. If all six recorded polynomials are positive at the available $r$, the original sequence is positive at every $j$ by the recurrence in reverse order. No distinctness or separation estimate on the six bases is needed.

For each recorded polynomial $\sum_i a_i r^i$ pad to any degree $D$ at least its degree and check
\[
             \sum_{i\le j} a_i u^i v^{D-i}\binom{D-i}{j-i}\ge0
             \qquad(0\le j\le D)
\]
with strict positivity at $j=D$. These are the numerator coefficients after $r=ut/(v(1+t))$ with denominator $v^D(1+t)^D$. The [integer check](sixtyfive/clocksmall.py) gives first positive degrees $6,6,6,6,6,7$ in both tests in each row, and all later checks pass including the endpoint. The independent test computes ordinary sequence differences from the inhomogeneous recurrence instead of multiplying the geometric coefficients.

### The endpoint that requires another observation

At $m=2$, $n=2$ and gaps $(3,1)$ even the **sign** of $f$ is wrong. The preceding estimator cannot simply be extended. At $s=1/2$, however, every consecutive ratio strictly exceeds its limit 2. Compare with $s'\le1/4$ of the same prime. Write $l$ for the offset of its first match from onset. Its $R_4<2$, since
\[
 2c_3-c_4=5-5s'-28s'^2-22s'^3-5s'^4>0.
\]
Thus $l+b\le2$ by the last two matches. The following three cases exhaust the possibilities.

* $l=0,b=1$. Its $R_1$ is in $(3,7/2]$. At $1/2$ the first two ratios are $4,45/16$, bracketing the interval strictly.
* $l=0,b=2$. Its $c_2$ lies in $(6,135/16]$. The first three two-step ratios at $1/2$ are $45/4,55/8,1001/180$. Only the middle one could agree. But $6+9s'+3s'^2=55/8$ has irrational roots.
* $l=1,b=1$. At $s'\le1/8$ we have $R_3<2$ by substitution and [monotonicity](campaign64_clock.md#the-exact-initial-price), excluding the final pair. At $s'=1/4$ the required $R_2=135/56$ falls strictly between $22/9$ and $1001/440$, the third and fourth ratios at $1/2$.

Strict decrease in the time argument completes all three comparisons. This proves the five-reading result at cap one.

## Cap two in characteristic three

Now use the normalized $F_k=m^{k+1}D_{h+1+k}$ and $G_k=F_k/(1+m)^{2k}$ of the main proof. Two distinct positive zero counts can only be two and one. For $p=3$ apply the [four-slot displacement-one comparison](campaign65_clock.md#closing-the-small-prime-interval-for-hge5) directly. For $p=2$ the later sequence has depth two. Among four overlapping positions at least three agree. The two exceptional parities are opposite. Their order can reverse at most once as explained below, so relative positions 0 and 1 or 0 and 2 have to match. The later first ratio exceeds 5 and its first two-step ratio exceeds 18. The corresponding earlier ratios are at most $R_2(2,1/2)=103/24$ and $R_2R_3(2,1/2)=383/24$ by the initial comparison. This rules out that case at 2 too.

Assume henceforth four positive matches in six slots numbered 0 through 5, possibly including some unmatched zeros. For each explanation the valuations of ratios at these slots follow an affine line of slope $-a$ except at one residue class modulo $p$, where they lie **above** it. This follows from $F_k\equiv k+1\bmod m$. Take ratios against the same matched positive entry to fix the two intercepts. Where both sequences are ordinary the lines coincide, and where only one is exceptional its line is strictly lower.

For $p=3$ equal exceptional classes leave two ordinary matches, fixing the slopes. For distinct classes, two pairs in the two exceptional classes cannot lie on opposite sides of one cut in six slots, since each pair has gap three. Thus the sole ambiguity has one ordinary point and a repeated exceptional pair, with the opposite exception on the other side of the ordinary point. The slots are $0,3,4,5$ or their reversal. In the indicated order, let $X_i,X'_i$ denote the two $F$ sequences on those slots with $X$ exceptional on 0 and 3. There are a rational 3-adic unit $u$ and a positive integer $\delta$ such that
\[
                       X_i=u\,3^{(4-i)\delta}X'_i.
\]
The exponents follow from the two slopes and the ordinary slot 4. In particular $X_0$ has valuation at least four. But $X_3-X_0\equiv 3\bmod 9$, by the first-order formula even when $a=1$. In reverse order the difference is $-3$. Hence $\delta=1$. In forward order $X_4,X'_4$ reduce to $1,-1$ modulo three, but $X_3/3,X'_3$ both reduce to 1. This demands opposite signs for $u$. In reverse order all four residues change sign with the same contradiction.

For equal slopes $m$ agrees. There is a common ordinary point, so both $G$ sequences on the matches are proportional by a 3-adic unit. Suppose depths one and two both fit. At depth one
\[
                \Delta^2G_k\equiv -m+m^2 k\pmod{m^3}
                  \qquad(k\ge0).
\]
Indeed the [next-order proof](campaign65_clock.md#reducing-the-cap-to-three) gives the formula with a possible constant added to $k$ at $k\ge1$. The first four terms are $1,2-m,3-3m,4-6m+m^2$ modulo $m^3$, fixing the constant and checking $k=0$. At depth two the curvature is $-m^2$ modulo $m^3$ from $k=1$ onwards. If three distinct residues occur, the unit triangular test modulo $m^2$ suffices, including $k=0$ at depth two.

Otherwise there are two matches of each of two residue classes. The first pair has gap one or two. It cannot begin at the onset of depth two, by the strictly larger first one- and two-step ratios there even compared to the onset of depth one. Thus depth two has constant curvature at the precision just given. For a matched triple with offsets $0,b,c$, put $R=bc(c-b)/2$. Its 3-valuation is one. The comparison $b(G_{k+c}-G_k)-c(G_{k+b}-G_k)$ vanishes modulo $m^3$ at depth two if $m=3$, and has valuation at least $2a+1$ up to that precision in general. At depth one it gives
\[
             -mR + m^2 kR + m^2 R(b+c-3)/3\pmod{m^3}.
\]
For $a\ge2$ the first term wins. At $m=3$ choose the repeated class of the triple so $b+c\not\equiv1\bmod3$. The two choices give opposite nonzero sums of the three positions modulo three. This gives valuation two, still impossible.

## Cap two in characteristic two

At equal slopes four positive matches in six slots contain both parities, forcing coincident exceptional parities and a common ordinary slot. The proportionality factor of the two $G$ sequences is a unit. If three residues modulo four are present, choose one of each. The triangular test distinguishes depth one from depth two modulo $m^2$. Otherwise the slots are $0,1,4,5$. Use $1,4,5$, so both offsets start at least one past onset. In the previous formula $b=3,c=4,R=6$. All terms except $-mR$ at depth one vanish modulo $2^{a+2}$, as does the depth-two comparison. The first term has valuation $a+1$. Thus equal slopes force equal depths.

To exclude different slopes write $a<a'$ and use $X,X'$ for the corresponding normalized $F$ sequences on matching slots. For either positive depth and all $k\ge0$,
\[
 v_2(F_{k+2}-F_k)=
 \begin{cases}
 2 & h=1,\ m=2,\\
 1 & \text{otherwise}.
 \end{cases}
\]
For $4\mid m$ use the basic congruence, and for depth two at $m=2$ use the first-order formula. The exception follows directly from
\[
                        F_k=(2^{2k+5}+1-3^{k+3})/6 .
\]
In this exceptional sequence, at odd $k$ one has $v_2(F_k)=1+v_2(k+3)$ by factoring $3^{k+3}-1$. Indeed the first squaring gives $3^2-1=8$, each further squaring adds one to the valuation and an odd multiplier of the exponent does not change it.

**Coincident exceptional parities.** The only difficulty is three exceptional slots $t,t+2,t+4$ and one ordinary slot $i$. To the left of $i$ the first line is strictly lower. To its right the second is lower. At an exceptional match a distance $j$ from $i$, the valuation of the normalized term on the lower line is at least $1+j(a'-a)$. Two exceptional slots on the right would both give valuations at least two for $X'$, impossible by the difference test since $a'\ge2$. All three on the left would give valuations at least four on the two furthest $X$ terms. Thus $i=t+3$. The left pair forces $h=1,m=2$ and $a'-a=1$. At $t$ the valuation is at least four, so its depth-one offset $k$ is at least five. The consecutive ratio from $t+2$ to $t+3$ therefore lies strictly between 2 and $9/4$, since $R_8(1,1/2)<9/4$. For depth one at $m'=4$ the matching ratio is at most $R_4(1,1/4)<2$ since $t$ is exceptional and its offset is at least one. For depth two the ratio is above the leading tree base $2+1/4$ by [strict loop dominance](campaign64_clock.md#completely-unlabelled-start).

**Opposite exceptional parities.** Every match on the left of the single possible cut is exceptional for $X$, every match on the right for $X'$. Three on one side would have spacing two and strictly varying valuations along that arithmetic progression. The valuations of the two successive differences would then be unequal, contradicting the difference test. The only possible four slots are $0,2,3,5$. Put $e=v_2(X_2)$, equal to 1 or 2 by the difference test on $0,2$. On the right pair $v_2(X'_3)=1$. Thus $a'-a=e+1$, and $X_0,X'_5$ have valuations $e+2(e+1),1+2(e+1)$ respectively. In particular both vanish modulo 32.

If both depths are one use the three-sample comparison already proved, for example on $0,2,3$. For different depths compare the consecutive ratio on $2,3$.

* At depth two it exceeds $2+s$ for the relevant $s$. At depth one on the right it is at most $R_3(1,1/8)<2$ since $a'\ge3$. At depth one on the left with $m\ge4$ it is at most $R_4(1,1/4)<2$, since slot zero is exceptional.
* At depth one on the left with $m=2$ we have $e=2$, $m'=16$ and $v_2(X_0)=8$. The formula on odd offsets gives $k\ge125$ there. Already $R_{16}(1,1/2)<33/16$ from the explicit $F$ formula. This falls below the depth-two ratio on the right.

**Two copies of depth two.** Here $m'=4m$ and agreement on $2,3$ requires
\[
                       (X_2/2)(X'_3/2)=X_3 X'_2.
\]
Use the depth-two generating function from [the main calculation](campaign65_clock.md#why-the-first-correction-has-coefficient-minus-one),
\[
 \sum F_j x^j =
 \frac{1-mx}{((1-2mx)^2-x(1-mx)^2)(1-(2m+1)x)}.
\]
The following residue check retains only the condition $X_0=X'_5=0\bmod32$ before testing the middle ratio. Here $u,v,x,y$ are $X_2,X_3,X'_2,X'_3$ modulo 32.

| $a$ | $u$ | $v$ | $x$ | $y$ | $(u/2)(y/2)-vx$ mod 16 |
|---:|---:|---:|---:|---:|---:|
| 1 | 26 | 21 | 5 | 14 | 2 |
| 2 | 10 | 15 | 13 | 30 | 8 |
| 3 | 18 | 27 | 29 | 30 | 8 |
| 4 | 2 | 19 | 29 | 30 | 8 |
| ≥5 | 2 | 3 | 29 | 30 | 8 |

To reproduce, expand the rational generating function modulo 32 through degree 47 for $m$ and $4m$, taking $m=32$ for the last row. In each list entries 8 through 11 repeat at 40 through 43. The recurrence of order four therefore repeats from index 8 with period dividing 32. For $0\le i<40$ take all pairs at $i+2,i+3$ on each side, retaining them on the left when the term at $i$ vanishes and on the right when the term at $i+5$ vanishes. Each side gives just one pair. This proves exclusion at **unbounded** offsets. Merely using the positions of the two exceptions would allow this pattern. The odd parts of the middle ratio carry the decisive distinction.

## Return to the wider comparison

The small clocks trade time for two different kinds of information. The depth-one conic removes the unknown time from a quadratic limit. The resulting inequalities distinguish geometric parameter bands even on a continuous interval, provided their scale ratio exceeds the stated separation threshold. Conversely the actual loop spectrum decides when that extrapolation fails, already at three readings with gaps $3,1$. At depth two the arithmetic calculation takes a candidate that passes a test on the locations of divisibility and returns to the **values** to disprove it. The walk check uses a root wait of weight one and down edges of weight $m$, with the first tree edge of weight $m+1$. Even-length root returns give the scaled averages directly, independently checking the rational recurrence.

This proof keeps the known prime and unit stride. It does not supply a uniform conditioning bound in the presence of real perturbations. In particular the strict separation between adjacent valuations need not translate to any appreciable separation of measured late ratios.
