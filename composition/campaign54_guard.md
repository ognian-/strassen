# Campaign LIV · A sharp spacing threshold and a bounded correction

[Minimum-start guard](campaign53_guard.md) · [Plan](campaign54_plan.md) · [Spacing examples](../artifacts/campaign54/spacing.json) · [Finite proof and sharp witnesses](../artifacts/campaign54/defects.json)

Use the positive shortcut $T(n)=(3^b n+b)/2$ with $b=n\bmod 2$. At a finite deadline two histories synchronize when both their final states and their numbers of odd departures agree. Write $W,C$ for the reference and competitor parity words, $x,y$ for their initial states. For a suffix $w$ of weight $s$ and length $m$, write
\[
  2^m x_m=3^s x_0+B(w),\qquad q(w)=\frac{2^m+B(w)}{3^s},
  \qquad M=\max_i q(W_{i:}).
\]
Here $q(\varnothing)=1$. A defect counts one occurrence of $00$, so $000$ costs two. We count the defects of the reference. The other word is unrestricted.

## Three results

1. **The isolated-zero height threshold is exactly 10, inclusive.** At or below it, any history reaching the same terminal state has at most as many odd steps in every proper suffix. The first possible failure without a height bound needs 26 steps. If one adjacent pair is allowed, the first failure height is four, attained. It needs two steps for a common endpoint, three with equal counts.
2. **At height at most 10 even arbitrary runs of zeros cost only a bounded correction.** On synchronized pairs the following bounds on $x-y$ are sharp. More generally the same terminal state alone bounds the normalized offset $D=(B(C)-B(W))/3^{|W|_1}$. These are maxima under the indicated budgets.

| Permitted adjacent pairs | Synchronized decrease | Maximum $D$ without fixing count | Maximum excess of competitor ones |
|---|---:|---:|---:|
| 0 | 0 | 1 | 1 |
| 1 | 2 | 21 | 3 |
| 2 | 18 | 83 | 4 |
| No limit | **20** | **83** | **4** |

3. **Any increase of the height cap permits unbounded synchronized decreases, even with no adjacent zeros.** For every $\eta>0$ the interval $10<M<10+\eta$ permits $x-y=8^m-5$ for every positive $m$. Both inputs are positive integers and the smaller input is genuine.

Thus for a reference with $M\le10$ the actual minimum requires testing at most the preceding twenty positive integers, or just two under one defect. All three statements concern a finite deadline. The [70 and 94 thresholds](campaign53_collatz.md) address the lag at a last negative crossing. They measure a different property.

## A suffix giving strict failure

Write $d_i=|C_{i:}|_1-|W_{i:}|_1$. With no adjacent zeros take the **last** violating index $i\ge1$. Necessarily $W_i=0,C_i=1,d_i=1,d_{i+1}=0$. All later excesses are nonpositive. By the [suffix summation identity](campaign53_guard.md#1-a-suffix-comparison-with-no-length-limit), at the next date
\[
  y'-x'=q(W_{i+1:})-q(C_{i+1:})\ge0.
\]
If there is another step it is one for both, since the reference zero is isolated and no later excess is positive. Thus the difference is even. The preceding one of $W$ forces $x'\equiv1\bmod3$, while $y'\equiv2\bmod3$. The least possible difference is four. Equality $q(W_{i+1:})=5$ would force $q(C_{i+1:})=1$, hence all ones, impossible at equal weights with different offsets. This proves $M>10$.

For a sharp example use the [two-word construction of LIII](campaign53_guard.md#3-tails-with-isolated-zeros-at-arbitrary-levels) with a changed entrance. For clarity write $y=3^k x+r$, $h=(r+1)/3^k-1$. Given reference bit $b$, the competitor bit $c$ is $b+r$ modulo two. Then
\[
                 k'=k+c-b,\qquad 2r'=3^c r+c-3^{k'}b .
\]
Start at $k=K\ge8$, $r=5\cdot3^K-1$. Emit $101$ first. The first two companion bits are $10$. After these two steps $r=(7\cdot3^K-1)/2$ and $k=K$. After the third, $k\ge K-1$ and $3.7<h<3.8$. Thus the remaining choices enter the proven decision interval with the last reference bit one. Use the same rule and the [verified level-six endings](../artifacts/campaign53/spaced.json). There is no boundary adjacency.

Call the resulting word $A_K$. It takes the relation to $(0,0)$. Throughout the initial three steps the height estimates from LIII still apply, with $0.20\le h\le7.40$ and levels at least seven. The same backward envelope $q\le1.19h+1.11$ and the same decay argument apply, since in the first $\lfloor K/2\rfloor$ steps every nine consecutive bits include a zero. Consequently $5<q(A_K)<6$, $M(A_K)<10$, and $q(A_K)-5$ tends exponentially to zero. Strictness follows from $q(A_K)-5=3^{-K}(q(C_K)-1)$ and the zero among the first two companion bits. The [implementation](fiftyfour/spacing.py) checks the finite paths independently of the estimates.

Now set
\[
                    S_K=(110)^K A_K .
\]
Give $x'$ this word and start the other history at $x'+4$. In fact $x'=8^K a-5$ and $x'+4=8^K a-1$. After the first $3K$ steps the states are $9^K a-5$ and $27^K a-1$, exactly the required relation. The companion begins with $3K$ ones. The endpoints and total counts agree on $S_K$. Choose $x'\equiv1\bmod3$ by adding a multiple of $2^{|S_K|}$. Prepending $10$ and $01$ now gives legal starts $(4x'-1)/3$ and $2(2(x'+4)-1)/3$, and a strict proper-suffix violation at index one. Each backward $110$ block sends $q$ to $5+(8/9)(q-5)$ and has maximum $2q$ when $q>5$. Thus the peak is exactly
\[
                10+2(q(A_K)-5).
\]
At $K=1024$ the excess is less than $1.24\cdot10^{-106}$.

For minimality in **length**, after $i$ there must be a suffix starting with one, equal weights and starts differing by $r\equiv4\bmod6$. Read backwards from $(0,0)$, keeping $k=-d\ge0$ on this suffix. An inverse edge from $(k',r')$ picks $b,c$ and requires the nonnegative integer $r=(2r'-c+3^{k'}b)/3^c$. A negative $r$ cannot subsequently reach zero under the forward formula, since $3^cr+c<0$. Store the exposed bit to forbid consecutive zeros. At suffix length $j$ drop levels above $24-j$, since each further step can remove at most one. Repeated states first seen sooner already permit every shorter completion. The first state $(0,r)$ with leading one and the required residue occurs at 24, with $r=4$. The graph has no imposed height restriction. Add the necessary two positions up to $i$. The 26-step example starts at 27,955,193 and 27,955,198. This example tests dominance. The next construction supplies actual smaller inputs.

### Arbitrarily large decreases

Fix $K$ so the preceding peak is in the requested interval. For any $m\ge1$ prepend $(110)^{3m}$ to $S_K$ and prepend $0^{3m}1^{6m}$ to its companion. Pick a positive $a$ so $3^{6m}a-5$ realizes $S_K$, possible by the unique parity residue modulo the corresponding power of two. Use
\[
      x=2^{9m}a-5,\qquad y=2^{3m}(2^{6m}a-1).
\]
These prefixes have equal weight and end at $3^{6m}a-5$ and $3^{6m}a-1$. Hence the two entire paths synchronize, with $x-y=8^m-5$. Additional $110$ blocks cannot increase the maximum. This family allows more and more positions slightly over 10. A fixed number of height violations would be a different restriction.

### Allow one adjacency

Any $00$ alone forces height at least four. The reference $8\to4\to2$ and competitor $2\to1\to2$ first violate dominance at the last bit. For equal counts use $5\to8\to4\to2$ against $4\to2\to1\to2$. Two bits with a reference $00$ and equal counts allow only $00$ for the competitor.


## Why a twenty-unit window suffices

The proof is an induction with a small finite part. [Integer construction](fiftyfour/defects.py) · [Rational edge verifier](../test_composition54_guard.py) · [States by level and threshold](../artifacts/campaign54/defects.json)

Read the two words backwards from their common terminal state. At a current suffix let $s,t$ be the two remaining weights. Put
\[
 d=t-s,\qquad D=x-3^d y=\frac{B(C)-B(W)}{3^s}=3^d q(C)-q(W),
 \qquad p=3^{\max(-d,0)}D .
\]
Here $x,y$ denote the current states and $p$ is integral. Write $q=q(W)$. Prepending bits $b,c$ gives exactly
\[
       d'=d+c-b,\qquad D'=\frac{2D+c3^d-b}{3^b},\qquad q'=\frac{2q+b}{3^b}.
\]
It suffices for upper bounds to require integral $p'$, even if some positive state constraints have been relaxed.

### A bound on every return from negative levels

Use the ratio
\[
                  L=\frac{2D+1-3^d}{2q-1}.
\]
At $d\le0$ the numerator on the next step, after scaling by $3^b$, is twice the old numerator plus $3^d-1$. The scaled denominator is twice the old denominator plus one. Thus nonpositive $L$ remains nonpositive. Positive $L$ contracts by at least the following amounts, written as upper multipliers,
\[
                 38/39\quad (b=1),\qquad 18/19\quad (b=0).
\]
Indeed $q\le10$ and when prepending zero we must have $q\le5$. We will certify $L<31/10$ at **every visit to zero level**, starting at the empty word. Between successive visits, a negative excursion reaching $-6$ or lower contains at least six downward and six upward steps. Downward steps have $b=1$, upward steps $b=0$. Its positive return therefore has
\[
                 \frac{D}{q-1/2}<\alpha
                 =\frac{31}{10}\left(\frac{38}{39}\frac{18}{19}\right)^6 .
\]
The right side is below 1.918. The bound assumes the induction hypothesis only at the preceding visit. An excursion ending below zero need never return. There $D<(31/10)(10-1/2)<30$ by the same contraction. If at most one defect has occurred the verified zero-level bound strengthens to $L\le2$, so $D<19$ on such a negative segment. With no defects the isolated-zero lemma applies directly.

At a return of negative $D$ to $d=0$ we have $q>1-D$. Equality would require the other word to be all ones, forcing the identical reference at equal weight. Hence only $-8,\ldots,-1$ need consideration. When $d<0$ and $p\le0$, no positive return is possible. In fact for $k=-d\ge1$ a backward step while $d'\le0$ gives
\[
                        p'=(2p+c-b3^k)/3^c.
\]
A negative $p$ stays negative. A multiple of three at such a level means $y$ is divisible by three, so no earlier competitor one is possible. In particular this covers $p=0$. Any return at all requires a competitor one.

The short bound for one defect needs a special check. A positive return from a negative excursion ending with at most one defect must have left $d=0$ with $D>0$. By induction at zero defects $D\le0$. Thus the one defect has already occurred, and $D=1$ or 2. Entry at level $-1$ gives $p=2D-1$, either one or three. Three prevents return. From one, while staying positive and capable of returning, the only values are one and two. Two occurs only after prepending zero. The next reference bit must be one, and its only positive integral possibility is $4-3^k=1$ at $k=1$. From $p=1$ prepending one gives a nonpositive value. A positive excursion of this type cannot descend below $-2$ and return. These checks use the induction hypothesis for an already visited zero level.

### The finite closure

Remember $(d,p,g,j)$, with $g$ the leading reference bit (one for the empty suffix) and $j$ the number of adjacencies capped at three. For every retained state record a strict lower bound $q>u/20000$ using integers. Keep the **smallest** such $u$ on merging. This direction relaxes the guard, so pruning cannot create a false exclusion.

* Start at $(0,0,1,0)$ with $u=19999$. At every $g,j$ also allow the eight negative returns at $d=0$ with $u=20000(1-D)$.
* For $j=2,3$ admit every positive integer $D<9.5\alpha$ on a deep return, either $g$, with $u=\lfloor20000(1/2+D/\alpha)\rfloor$. For $j<2$ such a positive deep return was excluded above.
* Try all four bit pairs. Reject nonintegral $p'$. Stop the excursion below $-5$ or at negative level with $p'\le0$ or $3\mid p'$. All possible returns from these discarded states were covered by the preceding rules. Set $g'=b$ and add $[g=b=0]$ to $j$, saturating at three.
* Replace $u$ by $\lfloor(2u+20000 b)/3^b\rfloor$. On every insertion, including seeds, impose at least $20000(2-g')-1$. Discard if the resulting integer is at least 200,000. Propagate every strict improvement until the table is closed. **There is no cutoff on positive level, displacement or word length.**

| Capped $j$ | Records | Bound on $D$ at $d=0$ | $d=1$ | $d=2$ | $d=3$ | $d=4$ | Upper ratio at zero |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 | 25 | 0 | 1 | 3 | – | – | 0 |
| 1 | 47 | 2 | 6 | 12 | 21 | – | 2 |
| 2 | 2,779 | 18 | 26 | 38 | 56 | 83 | $340000/112221$ |
| 3 | 2,845 | 20 | 26 | 38 | 56 | 83 | $340000/112221$ |

No larger positive level occurs. The relaxation includes a spurious $d=2$ at zero defects, removed by the isolated-zero proof. At zero level the last column uses $2D/(2u/20000-1)$ for positive $D$. This verifies the induction hypotheses on all returns. More explicitly, on the finite portion of each segment the retained lower bound is valid by induction on prepended bits. On entering a discarded negative portion the next return is a seed by the argument above, or the path ends inside that portion with the stated ratio bound. This proves coverage irrespective of the number of segments. The [second check](../test_composition54_guard.py) verifies the seeds, every edge inequality in rational $D$ coordinates and the stated maxima. The certificate covers all words including those longer than every displayed example.

### Attainment

| $W$ | Reference | Competitor | Terminal | Extra ones | $D$ |
|---|---:|---:|---:|---:|---:|
| 0100 | 10 | 8 | 2 | 0 | 2 |
| 0100 | 426 | 15 | 80 | 3 | 21 |
| 010100111111100 | 2,722 | 2,704 | 1,640 | 0 | 18 |
| 010100111111100 | 1,837,730 | 22,687 | 1,103,888 | 4 | 83 |
| 0011101001111111111111100 | 18,330,652 | 18,330,632 | 211,646,378 | 0 | 20 |

The zero-defect normalized offset one is attained by $4\to2$ and $1\to2$. Equal-count examples attaining each upper bound necessarily give the smallest synchronized start. A common endpoint without equal counts alone cannot certify that claim. All witness words, including the competitors, are in the [replay](../artifacts/campaign54/defects.json).
