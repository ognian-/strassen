# A uniform obstruction to cancellation at degree eight

[Prediction](fiftyseven/higher.md) · [Earlier compass formula](campaign56_compasspairs.md) · [Balanced census](fiftyseven/doublepower.py) · [Results](../artifacts/campaign57/doublepower.json) · [Degree ten](campaign57_tenth.md)

Suppose two cyclic sign words have equal powers. Write $\tau_j=\sigma_j\sigma_{j+1}$ and $D_h$ for the difference between the two cyclic autocorrelations of $\tau$ at lag $h$. Then $D_0=D_1=0$, $D_{-h}=D_h$, all entries are multiples of eight and their sum over a period is zero. Indeed $D_1$ is the ordinary lag-two difference, and the two sums of $\tau$ agree by lag one. For the divisibility, flip all signs of one word if needed so the two sums agree. This is possible by equality of power at zero frequency. Write each sign as $1-2x_i$. Expanding the product of the four signs at $j,j+1,j+h,j+h+1$, every contribution of degree at most two has equal sum on the two words by the common sign count and pair correlations. Each remaining term is divisible by eight. This also covers coincident indices.

**Theorem.** Suppose $g$ divides the common length and $D$ is supported on multiples of $g$. If
\[
             \max_h |D_h|\ \le\ 8(16^g-4^g),
\]
the full weighted difference at order eight vanishes **only if $D=0$**. In particular any nonzero difference of amplitude at most 96 survives, at every length. This covers all pairs through length 48 from the bound $|D_h|\le 2n$, and all differences of amplitude at most 1,920 confined to even lags. The argument does not require the first differing lag to dominate the tail of the series.

## A necessary divisibility

Set $d_j=D_{gj}/8$ and let $p$ be its least positive period. Then $L=gp$ is a period of $D$. With $a=(567/256,603/64,63/4,9)$ the [degree-eight formula](campaign56_compasspairs.md#explicit-formula), before the common division by $n\log2$, can be written as
\[
 -\frac{135}{128}D_2+
       \sum_{i=1}^{4}a_i\,
        \frac{\sum_{h=0}^{L-1} D_h 2^{ih}}{2^{iL}-1}.
\]
This follows from periodicity and reflection and uses the special weight $189/512$ at lag two. Let $M=2^{2L}+1$. It is coprime to every denominator through $i=3$, to $2^{2L}-1$, and to nine. For instance a common divisor with $2^{3L}-1$ would give $2^L=-1$ and $2^{2L}=-1$ modulo an odd divisor. Therefore cancellation implies
\[
                M\ \mid\ \sum_{j=0}^{p-1}d_j 16^{gj}.
\]

We use one elementary device for interpreting this constraint. Take a length $m$ and an integer $B>1$ with $M=B^m+1$. Extend a vector $f$ antiperiodically, so $f_{i+m}=-f_i$. Suppose $f_{-i}=f_i$ and $M\mid\sum_{j<m}f_jB^j$. On these sequences let $S$ be the shift corresponding to multiplication by $z$ modulo $z^m+1$. Then $(B-S)^{-1}f$ is integral. Indeed the quotient of $\mathbb Z[z]/(z^m+1)$ by $B-z$ is exactly $\mathbb Z/M$ via evaluation at $B$. Reflection gives integrality also for $(B-S^{-1})^{-1}f$. Thus the unique rational solution $H$ of
\[
              f_i=(B^2+1)H_i-BH_{i-1}-BH_{i+1}
\]
is even and satisfies
\[
       \|H\|_\infty\le\frac{\|f\|_\infty}{(B-1)^2},\qquad
       H_{i+1}\equiv H_{i-1}\equiv B H_i\pmod1.
\]
Use the largest absolute coordinate for the norm inequality and apply the two integral inverses for the congruences.

## Odd least period

Take $m=p$, $B=4^g$. Reduce $\sum d_j z^{2j}$ modulo $z^m+1$ to get $f$. Doubling permutes the indices modulo odd $m$, with a possible sign on reduction. Reflection of $d$ gives the required evenness, $f_0=0$ and $\|f\|_\infty\le B^2-B$. The congruences imply period two modulo one. Since $m$ is odd, $H_{i+1}\equiv-H_i$ and $(B+1)H_i$ is integral. At zero,
\[
               (B^2+1)H_0=2B H_1.
\]
The two integer multipliers are coprime since $B$ is even. A nonzero $H_0$ would have magnitude at least $2B/(B+1)$, strictly larger than the upper bound $B/(B-1)$ for $B\ge4$. Hence $H_0=0$ and all $H_i$ are integers. If $H$ has a nonzero maximum in absolute value, choose the first such maximum after a zero. The previous neighbor is smaller by at least one. At that index
\[
              |f_i|\ge (B-1)^2+B=B^2-B+1,
\]
a contradiction.

## Even least period

Set $m=p/2$, $B=16^g$ and $f_j=d_j-d_{j+m}$ for $0\le j<m$. Again this is the required even antiperiodic vector. Its norm is at most $2(B-\sqrt B)$. Consequently $\|H\|_\infty<1/2$. Its period two modulo one is now an actual period. For even $m$ antiperiodicity forces zero. For odd $m$ the solution alternates, so $f_j=A(-1)^j$. The divisibility condition gives $B+1\mid A$ by the geometric sum. Since $\sum_j d_j=0$ over its period, $\sum_{j<m} f_j=A$ is even. Hence a nonzero $A$ would have magnitude at least $2(B+1)$, too large. Thus $f=0$ and $d$ has period $m$, contradicting minimality. This completes the proof.

## What this rules out

The implication uses both reflection and a bound on the actual integer coefficients. There is no corresponding implication for arbitrary real combinations. Even over the integers take the polynomial
\[
 z^3(z-1)^2\prod_{i=1}^4(z-2^i)(2^iz-1)
\]
and repeat its coefficients at period 16. The resulting nonzero symmetric sequence vanishes at lags zero, one and two, has zero sum and kills every geometric term separately. Scaling by eight ensures the same congruence as a sign difference. Its entries are far outside the physical bound for that length. This check is useful when relaxing measured correlations to unconstrained linear data. A single physical cancellation outside the theorem remains a separate question.
