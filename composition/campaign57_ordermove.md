# How many phases must move to improve precision?

[Forecast](fiftyseven/power.md) · [Earlier lexicographic comparison](campaign56_returnphase.md) · [Actual finite designs](fiftyseven/ordermove.py) · [Weights, angular motion and edge prices](../artifacts/campaign57/ordermove.json)

Use the closed chronological switch path of length $\ell=k(8+2\sqrt2)$ with normalized power $P=|W|^2/\ell^2$. A sign flip changes $W$ by at most four. The reference collinear marking uses $w_j=2^{-j}$ for $0\le j<k$. The two middle phases after rotating the compass are $w_j-i\sqrt{1-w_j^2}$ and $-w_j-i\sqrt{1-w_j^2}$. The chord phase is one, with all other phases $-i$. Thus
\[
           \Re W=-4k+2\sum_j w_js_j
\]
and $\Im W$ is independent of the signs. The first unwrapped log is $\Re W$.

**Three switch positions are necessary and sufficient for any strict improvement of the log gap** within this real-weight model, for every $k\ge4$. For an unbounded bit saving in power, allowing an arbitrarily slowly growing number of positions is necessary and sufficient if the retuned positions may be chosen. This second statement uses the separated-sums theorem cited [in LVI](campaign56_returnphase.md#a-different-ordering-and-a-return-to-the-address-problem). The necessity for a bounded number even allows general phase changes at the selected switches.

## The first strict improvement

Scale the weights by $F=2^{k-1}$. A log improvement requires spacing strictly greater than one among all subset sums of the new real list in $[0,F]$. Negative weights can be reflected. The unit weight must move. Suppose only one other, $2^j$, can move.

* If $j\ge2$, all even numbers in $[0,F]$ except odd multiples of $2^j$ occur as differences of retained subset sums. Indeed the lower even weights supply every even offset from $-(2^j-2)$ to $2^j-2$, and the higher weights supply the available multiples of $2^{j+1}$. For $j=k-1$ only the offset about zero is needed. Both new weights and their absolute difference must then be strictly within one of odd multiples of $2^j$. The difference of two such weights is within two of an even multiple, incompatible with the required third condition.
* If $j=1$, the multiples of four through $2F-4$ are retained sums. Write the new weights as $u<v$. They must both be below $F-1$ because $F$ is retained and $v-u>1$, so $u+v<2F-3$. Two of $0,u,v,u+v$ must have distance at most one modulo four. Their positive difference is within one of an available multiple, contradicting the improvement.

For attainment change just the three smallest. Set $G=7\cdot2^{k-4}$. With denominator $G$ keep the upper weights and take the last three numerators $G-1,G-2,G-4$. The unchanged integers are seven times a binary list with sum $2G-7$. Modulo seven just the empty and the full new subset collide. Their difference $3G-7$ exceeds the full unchanged sum. Distinct integral sums now give exact log spacing $4/G$, a factor $8/7$ better. Within the fixed conjugate-phase family the three changes use six physical departures. The proof makes no optimality claim for the normalized power with three changes.

## How much ordering needs to be free?

Let the highest $m$ signs determine contiguous blocks, internally lexicographic on $q=k-m$ signs, with the same internal order. Allow any permutation of the blocks. If $B$ is the greatest rank distance across any edge of the $m$-cube in the block order, a full cube edge has displacement $2^q B$. Applying the uniform cube variance inequality to block rank gives
\[
          (4^m-1)/12\le m B^2/4 .
\]
Indeed each conditional bit difference contributes at most $B^2/4$ to the sum of conditional variances. In a Walsh expansion that sum counts each nonconstant square at least once. Since a single flip changes normalized power by at most $8/\ell$, the minimum gap is $O(\sqrt m/(k2^k))$. The possible saving is at most $\tfrac12\log_2 m+O(1)$ bits.

For collinear switch differences the sharp order is
\[
       \Theta\left(\frac1{k\,2^q f_{\mathbb R}(m)}\right)
\]
where $f_{\mathbb R}(m)$ is the least possible largest element with real subset sums spaced by at least one. Fix the low word. Some pair of high choices has complex distance at most $4/f_{\mathbb R}(m)$ by rescaling the collinear increments. Their power ranks differ by at least $2^q$. Conversely take the high separated weights times $2^q$ and the low binary list $1,2,\ldots,2^{q-1}$, scaling all by $2^q f_{\mathbb R}(m)$. The high blocks are then disjoint with full spacing at least one before scaling. The turned chord keeps the real part at most $-2k$, giving the lower comparison and also a log gap of at least $4/(2^q f_{\mathbb R}(m))$.

## How many actual positions need retuning?

A block code can rescale every old weight. To keep the physical middle of the list exactly fixed, choose an integer separated list of length $m$ with largest weight $f(m)$. Put
\[
        t=\left\lfloor\log_2(2^{m-1}/f(m))\right\rfloor,\quad
        D=2^{k-1-t}.
\]
Keep the $q$ old positions with original scaled numerators $2^t,\ldots,2^{t+q-1}$, using only powers of two here. With denominator $D$ these unchanged phases give the low binary list. Use the other $m$ positions for the high weights times $2^q$, which fit since $2^q f(m)\le D$. The new power gap is at least $16k/(D\ell^2)$ and the log gap at least $4/D$. This buys $t-O(1)$ bits on power. Under the earlier separated-sums result $t\to\infty$ whenever $m\to\infty$. The onset can be very late.

Conversely, permit arbitrary unit phases on $m$ switch pairs, leaving the other reference differences intact. Regardless of order, an independent random sign word has $\mathbb E|W-\mathbb EW|^2=\sum |d_j|^2\le4m+16/3$ for the actual vector differences $d_j$. At least half the words lie within radius $\sqrt{2(4m+16/3)}$ of the mean. Their powers occupy an interval of length $O(\sqrt{m+1}/k)$. Some two therefore differ by $O(\sqrt{m+1}/(k2^k))$. The same argument bounds the unwrapped log gap by $O(2^{-k}\sqrt{m+1})$. Replacing the count by the sum of **squared** angular movements gives the same necessity up to constants, since chord distance is at most angular distance and $|d_j|^2\le2|d_j^{\rm old}|^2+2|d_j-d_j^{\rm old}|^2$. This measures genuine physical movement in addition to the number of switches.

## Calibration and the other chord signs

For absolute measurement error, strict half the minimum gap is the sharp radius for a known reference, and the sum of the two log errors must be strictly below that threshold when subtracting an independently uncertain reference. If each gain is reported with relative error at most $\rho$, the interval width in log units is $\log_2((1+\rho)/(1-\rho))$. For gap $d$ the sharp boundary is $(2^d-1)/(2^d+1)$ for one reading and $(2^{d/2}-1)/(2^{d/2}+1)$ for two equally uncertain gains in a ratio. A common multiplicative gain cancels. An unknown reference costs one additional physical reading. These pointwise conditions use adversarial errors and include no averaging assumption.

Changing only the last phase from one to minus one reverses the chord contribution. The log gap is unchanged and the same set of squared magnitudes occurs under negating the word. But every gain is multiplied by $2^{8k}$, and so is the absolute gain separation. Leaving the original unturned chord after the common compass rotation instead gives a zero real offset, causing a power collision between every opposite pair. The two log experiments remain distinguishable. Thus the chord angle is a control for absolute gain error and the ability to use power at all.


## Nine-switch receipts

Keep the negative real contribution of the chord. The movement column sums the two middle phase changes in radians over the list. The edge column is the largest rank displacement of a single sign flip.

| List | Movement | Edge | Least power gap | Log gap | Least absolute gain gap |
|---|---:|---:|---:|---:|---:|
|Binary|0|256|0.00010534|0.015625|$9.96\cdot10^{-15}$|
|Three changed|8.53505|193|0.00011318|0.017857|$1.40\cdot10^{-15}$|
|Nine-place separated sums|15.93586|148|0.00012654|0.024845|$6.96\cdot10^{-17}$|

The first and third rows repeat the corresponding [LVI physical product controls](campaign56_returnphase.md#concrete-prices). The panel checks the exact order, block bandwidth and squared numerators for every block length up to nine and every total length four through thirteen. The fractional values and angles are numerical summaries. The asymptotic construction allowing few actual movements uses existence of the larger separated lists. It is not inferred by extrapolating these nine numbers.
