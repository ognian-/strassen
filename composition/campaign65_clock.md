# Two local clock readings from consecutive determinants and differences

[Problem](campaign64_clock.md) · [Return functions](campaign63_rootlaw.md) · [Predictions](campaign65_forecasts.md) · [Finite checks](../artifacts/campaign65/clocks.json) · [Changing Pascal readings](campaign65_pascal.md)

**Sharp result.** For every known prime and every depth cap $H\ge0$, at stride one with unknown nonzero gain and an arbitrary hidden positive start, exactly **$H+4$** consecutive readings identify the depth and magnitude despite one arbitrary wrong value. Positive depth also determines time. This chapter builds from the late-block test to the exact bound at $H\ge3$. The [short-clock argument](campaign65_clocksmall.md) completes the first two positive caps. At zero cap, two common entries of a pure exponential determine its ratio, so four suffice, and the same three-position lower witness works.

## A late clock with a known residue characteristic

Let $m=q^j=p^a\ge2$ and $s=1/m$. Observe the averaged return difference $D_n$ on positive indices with an arbitrary common nonzero gain. Retain the depth cap $h\le H$. At stride one and **known prime** the pair $h,m$ is determined from four clean consecutive values starting at any $n\ge\max(1,2H)$. With one arbitrary wrong value twelve such positions suffice. The actual starting index can be arbitrarily late. For any positive hidden start, $2H+11$ positions suffice with one error when $H\ge1$. These are initial estimates before the shorter comparisons below.

Take ratios to eliminate the gain. All honest ratios here are rational. At positive depth put
\[
           F_k=m^{k+1}D_{h+1+k},\qquad Y=(1+m)^2.
\]
We will show
\[
 F_k\equiv k+1\pmod m,\qquad
 F_{k+2}-2YF_{k+1}+Y^2 F_k\equiv -m^h\pmod {m^{h+1}}
       \quad(k\ge h-1).
\]
The first formula holds already at $k=0$. The first determinant $F_k F_{k+2}-F_{k+1}^2$ is therefore $-1$ modulo $m$. In the original four readings the ratio of successive two-by-two Hankel determinants has $p$-valuation exactly $-2a$. At zero depth both determinants vanish and the adjacent ratio is exactly $1/m$.

For positive depth multiply the next three entries at offsets $i=0,1,2$ by $m^i$ and call them $u_i$. Their common unknown scale includes the delay. Compute
\[
 \frac{(u_2-2Yu_1+Y^2u_0)^2}{u_0u_2-u_1^2}.
\]
Its $p$-valuation is exactly $2ah$. Thus even a completely hidden late start and an unknown real or complex gain leave a measurable integer depth. This uses the discrete arithmetic of the input, without needing a bound on the unknown gain. With one error put the readings into three disjoint blocks of four. Take the two agreeing answers, treating an invalid block as a failure. For arbitrary starting time skip the first $2H-1$ positions first. At depth zero gain and delay remain confounded. The delay at positive depth is recovered below.


## Why the first correction has coefficient minus one

Use $p_0=p_1=1$, $p_{h+1}=p_h-tp_{h-1}$, $v=t p_{h-1}/p_h$ as in LXIII. With $t=mx$ the generating function of the integers $F_k$ is
\[
 \sum_{k\ge0}F_kx^k=\frac{G(t)}{(1-x A(t))(1-x B(t))},\quad
 G=p_h^{-2}(1-v)^{-3},\quad A=(1-v)^{-2},\quad B=\frac{v}{t(1-v)}.
\]
These are formal power series over the integers. Reduction modulo $m$ gives $(1-x)^{-2}$. Let $w=t/(1-w)$ have constant term zero. Starting at zero, $h$ iterations give $v$ and $w-v=t^{h+1}+O(t^{h+2})$ by subtracting two iterations. Thus with $C=(1-w)^{-2}$ we have
\[
              A=C+O(t^{h+1}),\qquad B=C-t^h+O(t^{h+1}).
\]
Here is the cancellation needed for the unbounded late indices. The formal equation $Y=C(m/Y)$ holds because $w(m/Y)=m/(1+m)$. Hence
\[
 1-xC(mx)=(1-xY)Q(x,m),\qquad
 Q=\sum_{l\ge0}m^l Q_l(x),\quad Q_0=1,\quad \deg Q_l\le l.
\]
Indeed subtract $1-xY$ and divide each difference $x^j-Y^{-j}$ in the series for $C$ by $1-xY$. The remaining polynomial has degree $j-1$ before the external factor $x$. This argument takes place first with a formal variable $m$.

Multiply the generating function by $(1-xY)^2$. Replacing both factors by the common infinite law gives $G(mx)Q^{-2}$, whose coefficient at order $l$ in $m$ has degree at most $l$ in $x$. Restoring $B$ subtracts $m^h x^{h+1}/(1-x)$ modulo $m^{h+1}$. The change to $A$ does not contribute at this precision. All coefficients of $x^{k+2}$ with $k\ge h-1$ therefore give the second congruence, including in residue characteristic two.

## Changing the lattice and stride

At any stride $d$ prime to $p$, the same normalized determinant has residue $-d^2$ modulo $m$ and the raw successive ratio has valuation $-2ad$. For the difference use the shift $E$ on $k$ and factor
\[
 (E^d-Y^d)^2=(E-Y)^2\left(\sum_{i=0}^{d-1} E^i Y^{d-1-i}\right)^2 .
\]
On the constant leading correction the new factor contributes $d^2$ modulo $m$. Hence the scale-free second valuation still gives $2ah$. The offset factors for the three readings are now $m^{di}$. Even with the stride unknown but coprime to $p$, the first valuation gives $ad$ and the second gives $ah$ **only if** the correct $Y^d$ has been used. Do not infer the two separate inputs from the two products alone.

This transfers to the two integral lattice tests of [LXIII](campaign63_rootlaw.md#restricting-both-subject-and-probes) only at the level of recovering their parameter $s$. It does not choose between abstract integral probes and the actual stepped representation basis. The latter still requires the separate change of basis and retains the measured index. A stride divisible by $p$ can destroy both unit tests. If the residue characteristic is hidden, the [positive exponential bound](campaign64_clock.md#completely-unlabelled-start) still applies without it.


## Recovering the unknown stride and delay

A second observation resolves the concern about $Y^d$. For $p\ge5$, $p\nmid d$ and positive depth, even **unknown** stride is harmless in the four-reading test. We already know $ad$ and hence $m^d$. The first-order formula, including the shallow exception, is
\[
 F_k\equiv k+1 + m\left((2h+1)k+c_h\binom{k}{2}\right)\pmod {m^2},
 \qquad c_1=3,\quad c_h=4\quad (h\ge2).
\]
Indeed $G$ begins with $1+(2h+1)t$ and the linear coefficients of $A$ and $B$ sum to $c_h$. Extract the coefficient of $x^k$. Hence for readings scaled by $m^{di}$ the ratio
\[
                 \frac{u_2-2u_1+u_0}{u_1-u_0}
\]
has valuation exactly $a$. The denominator after cancellation of the unknown scale is congruent to $d$ and the numerator to $m c_h d^2$ modulo $m^2$ for the latter. This recovers $a,d$, so we can use $Y^d$ after all. The shallow and deeper leading coefficients even distinguish depths one and two modulo $p$ after normalization. At depth zero the ambiguity between $a$ and $d$ is genuine. The earlier conditional statement about the second valuation describes what is lost if one skips this first-order step.

With $h,m,d$ known, two consecutive samples recover the **time itself** for every positive depth. In fact $F_{k+1}/F_k$ is strictly decreasing. Work in the unscaled generating function of LXIII and omit the positive multiplier. It is
\[
       K_h(t)\prod_i(1-\lambda_i t)^{-1}
\]
where the $\lambda_i$ are the squared loop eigenvalues, by the continuant determinant. Write $\lambda$ for the largest. It dominates the squared tree spectrum by [the strict comparison](campaign64_clock.md#completely-unlabelled-start). Normalize the variable by $\lambda$. Combine the largest factor with $K_h$. The coefficients are partial sums of tree moments on $[0,1)$, with positive nonincreasing increments. Hence they form a strictly log-concave positive sequence. Multiplication by another geometric series of ratio $b>0$ preserves this property. If $z_k=x_k+bz_{k-1}$, the ratio $z_k/z_{k-1}$ is strictly larger than $x_{k+1}/x_k$ by comparing their weighted sums term by term, with an extra positive term in the numerator. Thus $z_k^2-z_{k-1}z_{k+1}=z_k x_k-z_{k-1}x_{k+1}>0$. Iterate over the other factors and undo the geometric normalization. Every stride ratio is a product of strictly decreasing positive ratios. On honest data enumerate $k$ up to the exact match, then divide out the known value to recover gain.

For a corrupt block avoid an unbounded search on a spurious ratio. First recover the common parameters by majority. Start the candidate delay searches on the three blocks in parallel, converting local time back to the first position and checking the inferred gain. Two honest blocks give the same answer and terminate. The ratio comparison has no uniform real error margin at late times since the ratios converge. Exact recovery does not give a stable late clock.


## A shorter worst-case horizon

There is no need to skip $2H-1$ initial positions when comparing two possible explanations. For $H\ge1$ **$H+11$ readings suffice** at known unit stride and known prime, against one arbitrary substitution. Compare the honest sequences before the substitution. They would have to differ at most twice. Let $z\ge z'$ be the counts of initial zero readings. Both are at most $H$. If $z=z'$ is positive, the synchronized onset test applies to the next four readings. For positive depths the recovered parameters and aligned zero count give the time as well.

Suppose $z>z'>0$. Unlike the step-one experiment, $d=z-z'$ need not equal the difference of the depths. It costs $d$ disagreements immediately, so only 1 and 2 need attention. Of at least eleven positions from the later onset, all but at most one coincide. Four consecutive matches force equal $m$ by the Hankel determinant ratio. That first valuation used only $F_k\equiv k+1\pmod m$ and holds at every nonnegative offset. Comparing two adjacent matches after the common scaling by $m^i$ gives
\[
 (k+1)(k+d+2)\equiv(k+2)(k+d+1)\pmod m.
\]
Thus $m\mid d$. At $m=d=2$ every post-onset position matches. The later first ratio is $2h+2$, even. The earlier third ratio at depth $h'\ge2$ has valuation zero since $F_3\equiv2\pmod4$ by the first-order formula, $F_2$ is odd and $R_3=F_3/(2F_2)$. At earlier depth one strict decrease gives $R_3<R_1=4$, below every possible first ratio. This excludes the last displacement.

Otherwise $z'=0$. A difference $z>2$ is impossible. Starting at position $z+H$ counted from one, both positive-depth sequences have offset at least $H-1$. There are at least $12-z$ positions available and only $2-z$ discrepancies left. Hence one common clean block of four must exist, since $12-z\ge4(3-z)$. Apply the late test. At positive depths it identifies both signals completely. At zero depth it identifies the magnitude, with the old unavoidable delay ambiguity. The earlier lower bound $H+4$ still applies.

For a finite decoder one can first recognize at least three putative initial zeros by the onset cases or try all positive zero counts. For a candidate with zero initial zeros there are three disjoint late blocks of four. Use the majority test and parallel delay recovery above. Check each resulting candidate on the whole input with the declared error budget. If an initial-zero case is genuine, its finite verification can run in parallel with the other attempts. At synchronized onset the first four honest positions are consecutive after the zeros, so enumerate pairs of matching positions and solve their strictly increasing ratio for $s$ for each proposed depth.


## Exact horizon in residue characteristic at least five

The five late positions left at the old lower bound are enough. Keep stride one and the prime $p\ge5$ fixed and known. For $H\ge2$ the exact length with one wrong reply, even for an arbitrary hidden positive start, is **$H+4$**. We use the same zero-count split as above. The case $H=0$ follows from the one exponential, so take $H\ge1$.

For $z>z'>0$ use just the first four positions after the later onset. At least three agree if $d=1$, all four if $d=2$. In the later sequence all four normalized $F$ terms are units at $p$. In the earlier one at most one fails to be a unit. Taking the ratio at two common unit positions therefore gives the same $a$ on both sides. Cross multiplication modulo $p$ now forces $p$ to divide $d$ times the gap between them, impossible for a gap from one to three. Equal positive zero counts still use the synchronized comparison of [LXIV](campaign64_clock.md#the-exact-initial-price).

When $z'=0$ there are $5-z$ positions from position $z+H$ on. At most $2-z$ discrepancies remain. Choose three arbitrary common entries there, at offsets $0,b,c$ from the first of them with $0<b<c\le4$. A pure exponential agrees with no positive-depth sequence at all three, since the positive-depth logarithm is strictly concave. Two depth-zero signals agreeing there have the same $m$.

At positive depth use any **four** common entries among the first six positions of the entire comparison, ignoring positions in the initial zero prefix of the longer explanation. There are four since the zero discrepancy already counts. Write their original indices relative to the beginning as $i$. Taking valuations of ratios cancels the gain. For each explanation these valuations agree with an affine line of slope $-a$ except at one possible residue class of $i$ modulo $p$, where they lie **above** it. This follows from $F_{k+i}\equiv k+i+1$ modulo $p$, translating the offset as needed.

Two different slopes cannot fit. If their exceptional residue classes are the same, they agree on the other two or more positions. If distinct and each occurs only once or less, again at least two positions lie on both lines. The one remaining possibility is a repeated exceptional class at the two endpoints of a six-position window in characteristic five. At both endpoints one line lies strictly below the other, so the same holds throughout the interval. This would require its exceptional class at every common entry. Thus $a$ is determined. This extra comparison is important. Three positions alone could admit two different lower supporting lines.

Return to the three late common entries. Normalize by $m^iY^{-i}$ at the three offsets, obtaining $w_i$ up to a common scale. Before scaling by the unknown factor the second difference at every intermediate offset is $-m^h$ modulo $m^{h+1}$ since $Y\equiv1\bmod m$. Therefore
\[
 b(w_c-w_0)-c(w_b-w_0)
       \equiv -m^h\,bc(c-b)/2\pmod{m^{h+1}}
\]
in that normalization. The coefficient is a unit. Dividing by $w_b-w_0$ removes the scale because the latter has unscaled residue $b$. This proves that $ah$ is determined. Strict ratio monotonicity fixes the positive-depth delay and gain. This is a minimum-distance argument, with the old lower bound witnessed by the first three nonzero values at the maximum depth. For $H=1$ the proof with six samples works by the same reasoning, giving 5–6. For five use the [three-position conic test](campaign65_clocksmall.md). The exact conclusion for larger $H$ retains the given prime and stride.

## Small primes need fewer late slots too

The same unit-stride comparison gives upper bounds **$H+7$ at 2 and $H+8$ at 3** for $H\ge1$. With $z'=0$ take the late window starting at $z+H$. There are at least six matches within eight positions for 2, seven within nine for 3. The exponential case again uses strict concavity.

At 2 coincident exceptional residues give two common normal positions. If distinct, every match is exceptional for just one of the lines. Their strict order could reverse only once. But splitting eight consecutive slots into an initial part taking only one parity and a final part taking only the other retains at most five slots. At 3 equal exceptions again give two ordinary positions. With distinct exceptions either two common normal positions exist or all three occurrences of each exceptional residue must occur, forcing alternating strict comparisons. Hence the slope is fixed.

For 2, six positions meet at least three residue classes modulo four. Choose three such representatives and measure their gaps $b,c$ relative to the earliest, naming an odd gap $b$. Exactly one of $b,c,c-b$ is twice an odd integer. For 3 take three distinct residues modulo three. In both cases the displayed triangular coefficient and the denominator residue are units, giving the depth as before.

If both zero counts are positive and distinct, displacement two leaves all positions intact, and at displacement one there is at most one discrepancy among at least seven slots. At 3 use four consecutive matches among eight as before. At 2 use the parity slope test on six common slots among seven (there are at least two ordinary points for coincident exceptions), then the adjacent comparison. The displacement-two exception at $m=2$ was excluded above. The synchronized argument is unchanged. The price for either small prime still has lower bound $H+4$.

## Closing the small-prime interval for $H\ge5$

In fact **$H+4$ is sharp for every known prime once $H\ge5$**. With $z'=0$ use the slope argument above on the first nine positions (eight suffice at 2). The discrepancies at zeros count toward the two, so this gives the same $m$. In what follows the two unscaled normalized sequences, compared at their respective offsets, differ at the matches by a fixed rational unit at $p$. Indeed the normalizing slopes are identical and there is a position normal in both by the slope proof. This permits division-free comparison of curvature even when a short gap is divisible by $p$. As before the exponential cannot match the strictly concave logarithm at three places.

Write $G_k=Y^{-k}F_k$ and $\Delta^2G_k=G_{k+2}-2G_{k+1}+G_k$. In addition to the earlier congruence we need
\[
 \Delta^2G_k\equiv0\bmod m^{\min(k+2,h)},\qquad
 \Delta^2G_k\equiv m^h c\bmod m^{h+2}\quad(h\ge2,\ k\ge h)
\]
for a constant $c\equiv-1\bmod m$. Indeed substitute $x/Y$ in the earlier generating function and multiply by $(1-x)^2$. The uncorrected term has degree at most $j$ at order $m^j$, also after substitution. Each first correction from $A-C$ or $B-C$ has the form $m^h P(x,m)/(1-x)$, with $\deg P_j\le h+1+j$ at order $j$ in $P$. This follows by the extra factor $x/Y$ from differentiating a denominator and the degree bounds on the other series including $Q^{-3}$. Quadratic corrections vanish modulo $m^{h+2}$. Thus the coefficients of $x^{k+2}$ are constant at the stated precision for $k\ge h$. The leading term is the old $-m^h$ already from $k=h-1$.

Suppose $h<h'$. If $h=1$, take three matches in the initial comparison with unit triangular coefficient by the eight- or nine-slot argument. The larger depth has curvature zero modulo $m^2$ everywhere and the smaller has $-m$ everywhere at that precision, impossible. Otherwise use three of the late matches from $z+H$, available in a window of width five. The smaller depth now has constant curvature at precision $m^{h+2}$, since offsets are at least $H-1\ge h$. The larger has either zero or constant curvature divisible by $m^{h+1}$ at that precision by the first congruence and the earlier leading term. In the triangular comparison, $bc(c-b)/2$ for three positions in five has $p$-valuation at most one except for $p=2$ and gaps $2,4$. Thus even after multiplying the difference of curvatures by that integer it cannot vanish modulo $m^{h+2}$. In the exceptional pattern $z=0$ and both discrepancies are internal to those five slots. Use the preceding match and the first and third slots, with gaps $1,3$ and odd triangular coefficient. The start is at least $H-2\ge h-1$, so modulo $m^{h+1}$ the lower curvature is $-m^h$ and the higher one vanishes. This finishes the depth comparison.

It remains to check $z>z'>0$. Displacement two has at least four intact consecutive positions. For displacement one at 3 the first four positions after the later onset have exceptional positions 2 and 1 respectively, numbered from zero. If both endpoints agree they fix the slopes. Otherwise both interior positions agree and force opposite strict orders of the lines, impossible when they also agree at one endpoint. Equal slopes contradict the adjacent comparison. At 2, four matches in five are impossible for distinct exception parities by the single-cut argument. If only four slots are available then $z=H$, so the later depth is $H$ and the earlier at most $H$. Even at $s=1/2$ and depth $H$, the earlier second and third ratios are strictly below the later first and second respectively at $s=0$, for $H\ge3$. Substitute the [first three coefficients](campaign63_rootlaw.md) and [fourth](campaign64_clock.md) and clear positive denominators. The differences up to positive factors are $2H^2-H-7/4$ and $16H^4+32H^3-94H^2-167H-75$, positive from three on by expansion about three. Use LXIV monotonicity in depth. Two of the first three overlapping positions would have to agree, impossible.

## Reducing the cap to three

For $H=3,4$ five common entries in the first seven slots suffice to fix the slope. At 2, distinct exceptional parities retain at most four by a single cut. At 3, distinct exceptions with fewer than two ordinary matches require either two occurrences of each exceptional residue or a triple of one. Two pairs of gaps at least three cannot occupy disjoint ordered ranges in seven slots. A triple spans both endpoints, also impossible. Coincident exceptions at either prime leave at least two ordinary matches at 3. At 2, if only one ordinary match occurs, the other four are the full repeated parity at positions $0,2,4,6$. This last case requires a separate check below.

At 2 suppose $a>a'$ and the unique ordinary agreement is at $i\in\{1,3,5\}$. To its right the line of slope $-a$ lies strictly lower, so its matched exceptional valuations **above that line** are at least two. Yet $4\mid m$ and $F_k\equiv k+1\bmod4$, so every other exceptional slot has valuation one. Hence $i=5$. On the left at positions 0 and 2, the other line lies lower by at least three, so both corresponding $F$ terms for $a'$ must have valuation at least four. These are consecutive odd offsets. For $4\mid m'$ this contradicts the same alternating valuation-one test. At $m'=2$, depth at least two, use $F_k\equiv k+3\bmod4$ on odd offsets by the first-order formula. At depth one the generating function modulo eight is
\[
  (1-8x+19x^2-12x^3)^{-1}
     \equiv (1+3x^2)^{-1}-4x^3(1+3x^2)^{-2}.
\]
Thus every other odd coefficient has valuation two. This finishes the slope check.

Five of seven slots still meet three residue classes modulo four. At 3 the only outstanding curvature comparison is smaller depth one with no common triple of distinct residues. Use positions $z+1$ through 6 numbered from zero, with at least four matches at offsets $k\ge1$. There are then exactly two matches in each of two residue classes. For $h=1$ the previous expansion has one quadratic correction modulo $m^3$, contributing $m^2 x^4/(1-x)^2$ to the series after taking differences. Thus for $k\ge1$
\[
 \Delta^2G_k=-m+m^2(C+k)\pmod{m^3}
\]
for a constant $C$. At higher depth curvature is constant modulo $m^3$ there. Pick a matched triple and write its gaps as $0,b,c$. Set $R=bc(c-b)/2$. Its 3-valuation is one. The triangular test at the lower depth gives
\[
 -mR + m^2(C+k)R + m^2 R(b+c-3)/3\pmod{m^3},
\]
since $\Delta^2\binom i3=i$. At $a\ge2$ the leading term wins immediately. At $m=3$ choose the repeated class so that $b+c\not\equiv1\bmod3$. The two choices give opposite nonzero sums of the three positions modulo three. Then the result has valuation two, while the higher-depth result is zero modulo 27. This proves sharpness for every known prime at **$H\ge3$**. The [short-clock comparison](campaign65_clocksmall.md) settles small-prime caps one and two.
