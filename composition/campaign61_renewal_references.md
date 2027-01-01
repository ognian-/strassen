# LXI joint 6 · A pilot carries its own name

[Renewal](campaign61_renewal.md) · [Prediction log](sixtyone/renewal.md) · [Exact bins and band pairs](sixtyone/renewal_references.py) · [Archive](../artifacts/campaign61/renewal_references.json) · [Marked phase return](campaign61_renewal_marks.md)

Three apparently similar requests give three different prices. Marking which reading survived can be paid by a tiny change of a pilot amplitude, by one coded redundancy or by drawing another group. The argument depends on what the instrument owns and when the choice is made.

## Fractional inverse with a missing side

Use the [two installed positive bands](campaign60_driftinverse.md#a-paid-gain-test-at-the-original-heights) at the stated truncation and the three finite law templates. Read both bands exactly times a common unknown amplitude and separate gains in $[\ell,u]=[1-10^{-5},1+10^{-5}]$. For a higher/lower template ratio pair with quotient $D>1$ put $G=u/\ell$. For $D>G^2$ the decision already separates. If $G<D\le G^2$, put $x=D/G$. Keeping the **first** gain visible with a pilot of pre-gain amplitude $v$ and absolute error $\epsilon$ separates the pair exactly when
\[
  2\epsilon<v\ell(x-1).
\]
Indeed if gains $(a,b),(c,d)$ in higher and lower histories fit identical measured bands, $Dad=bc$. Hence both $c/a$ and $b/d$ are at least $x$. Equality in the first at $a=\ell$ is possible by $c=x\ell,b=u,d=\ell$. The second is symmetric. When $D\le G$ even one exact side cannot suffice.

**Buying both pilots can fail.** If the two names are hidden, even the complete pair with equal amplitudes can be exchanged. Take $(\ell,\ell\sqrt D)$ and $(\ell\sqrt D,\ell)$. A loss of one unlabelled reading also fails. With a marked loss two purchases are necessary and sufficient in the strict accuracy range.

Now buy amplitudes $v,\lambda v$ for the two gains, $0<\lambda\le1$. Lose at most one pilot without its name and retain the other, corrupted within the same absolute tolerance. If both survive one may use either. For a common data pair the surviving readings have minimum gap divided by $v$
\[
  \min\left(\lambda\ell(x-1),\ (\ell-\lambda u/x)_+\right).
\]
Indeed $a,d\in[\ell,u/x]$, $b,c\in[x\ell,u]$. The first bound comes from the same labelled side, attained at $a=d=\ell,c=u,b=x\ell$. The second comes from the two low sides. For a positive bound take $a=\ell,d=u/x,b=c=u$. Otherwise put $a=\ell,d=\ell/\lambda,b=u,c=x\ell/\lambda$. Both are admissible. The high-side gap is at least $x$ times the second bound. The optimum is where the two bounds meet,
\[
 \lambda_*=(x-1+G/x)^{-1},\qquad
 \epsilon< v\lambda_*\ell(x-1)/2.
\]
Use the smallest overlapping $D$ since both bounds increase with $D$. This is an exact threshold over this two-pilot design with peak pre-gain amplitude $v$. An improvement beyond it would need different allowed signals or a change to the loss contract.

On the [frozen LX bands](../artifacts/campaign60/driftinverse.json), no pilot is needed at heights 256 or 4096. At 65536, weight against time is the critical pair. Attenuation of **19.99972665 ppm** on the second pilot suffices, with strict error below approximately **7.58081788 ppm** of $v$. These figures use exact arithmetic on the recorded finite decimals and agree at both quadrature orders. They are conditional on those templates. No certified integration enclosure for the continuous law is implied. A lower pilot frequency scales the absolute tolerance linearly. For a separately paid Bernoulli pilot with $uv\le1/2$, the two close alternatives and elementary variance and divergence bounds give order $1/[v(x-1)^2]$ draws at fixed confidence, since $\lambda_*$ stays bounded away from zero.

## Green with two unknown multipliers

Use the eight settings and two **direct** bins of [the actual LIX inverse](campaign59_rayscan.md#a-paid-bit-reduces-the-number-of-slopes-and-the-precision-loss). Fix uniform margins and permit an arbitrary positive $5\times5$ joint table. Given a common uniform threshold $t$ in bin $I$ and slope $k$, the double-miss kernel at states $i,j$ is $(1-it)_+(1-jkt)_+$. Integrate against $dt$ on $I$, without renormalizing. Write $M$ for the table reading, $T$ for the independent-table reading and $v=\int_I \sum_i(1-it)_+/5\,dt$ for the known direct marginal. Sharing selects the joint table, a restart uses the independent table, both at the same threshold. Thus $M,T\le v$ even though a restart has introduced a known background. A single gate thins each output.

Allow independent $(g,\rho)$ **per bin**, held across the attempts for that bin. Charge the receiver for each additional scalar population channel. Put $\alpha=g$, $\beta=g\rho$. The input scalar and two pilot means are
\[
 Y=\alpha T+\beta(M-T),\qquad A=\alpha v,\qquad B=\beta v .
\]
The second pilot requires a marginal event **and** a locked branch. Without such a branch right, the ordinary marginal buys only $A$. With both,
\[
 M=T+(vY-AT)/B.
\]
These two references per independently changing bin suffice and are necessary generically in the menu of gain, locked and unlocked marginal events. Indeed the 16 direct kernels have an invertible linear map on the 16-dimensional zero-margin chart. Near an interior table any one $M$ can change independently. With $A$ alone, vary $\beta$ and compensate $M-T$ if nonzero. With $B$ alone, vary $\alpha$ and compensate using $T>0$. With $\alpha-\beta$ alone the same variation uses $M>0$. All keep strict positivity for a small enough change. If the two bins share the multipliers, two pilots on either positive bin suffice per setting, and the same lower proof moves both readings. This calculation treats readings as scalars. A paid branch flag on every request or both individual outcomes of a common gate changes the experiment.

For $1/2\le g\le1$ and $1/8\le\rho\le1/3$, add a third pilot $C=(\alpha-\beta)v/64$ by separately retaining an unlocked marginal with probability $1/64$. Erase any one **pilot** and the surviving names. Failure of the input channel itself is excluded. The smaller-to-larger ratios for $AC,BC,AB$ are respectively in
\[
 [2/3,7/8]/64,\qquad [2,7]/64,\qquad [1/8,1/3].
\]
The holes between these intervals allow thresholds $1/40,15/128$. Within a pair the magnitude fixes each name, and the third mean follows by addition or subtraction. Thus **three** pilots suffice, and deletion leaving only one of two pilots meets the generic lower bound. If different losses occur only after a common reception gate, a zero gate on the reference dates need not affect the data. A reference from those dates cannot calibrate a surviving data channel without the held-multiplier promise. If an unknown extra process redraws a table **after** the branch flag, the observed effective $\beta$ on the data can move independently of the pilots. The same one-bin perturbation defeats even all three. This is the direction-versus-scale caveat of [LX](campaign60_receive.md#returning-the-paid-reference-to-green) in another form.

For absolute error $\epsilon\le v/10^6$ on all included channels, the larger surviving pilot is at least $v/16$ before error, so the ratio test is stable. The reconstructed $\alpha,\beta$ have errors at most $65\epsilon/v$ and the new denominator is above $1/17$. The recovered direct $M$ has error at most $131\cdot17\epsilon$ by direct subtraction. The [check](sixtyone/renewal_references.py) rebuilds the exact row matrix and its direct inverse multiplier $L\approx10710$, and tests the positive $1/400$ alternating perturbation with every erased pilot at three gain and lock combinations. The actual lowest marginal is $1/40$. For .01 table tolerance take
\[
 \epsilon\le\min(1/(40\cdot10^6), .01/(131\cdot17 L)).
\]
Thirty-two fractional bits suffice by downward rounding. Independent Bernoulli estimates can instead use $\lceil4/\epsilon^2\rceil$ trials per scalar at .95 simultaneous confidence over at most 64 channels by Hoeffding. This deliberately conservative count exceeds $2\cdot10^{19}$ per channel. It measures the cost of this robust certificate. It is not a necessary sample minimum.

## Grouped flags and the price of an unnamed test

Take [the LX exact quantile conjunction](campaign60_driftflags.md#unequal-cuts-and-an-arbitrary-boolean-test) with activation $q=c/j$ for large height $j$. Under rule A the 27 pass probabilities are $p=q^{1/27}$. Under B one hidden group has probability $p_H=q^{1/2}$ and the remaining groups have $p_L=q^{1/52}$. Each installation uses fresh primitive fields. The entire directory of conjunction flags alone has the same joint law. Yet on the original search the saving exponents are $163/4109$ and $2136/4109$. No number of unmarked flags tells the two bills apart.

Add a probe exposing a single group's pass bit on a fresh instance of this level. At a known light group the fixed-confidence testing cost is $\Theta(1/p_L)$, while at a known heavy group it is $\Theta(1/p)$. This follows by waiting for a positive with a fixed cap under the larger probability, since the ratio of the two tends to zero. A cap of smaller order leaves the all-zero observation overwhelmingly likely. The argument still applies if the conjunction is supplied for all these trials.

* With a fixed unnamed heavy position, one deterministic group can be heavy. Two distinct positions guarantee one light. A uniformly fresh private choice each time gives pass probability $(26p_L+p_H)/27$ under B, restoring the light order with one reading per date even without returning the position. No adaptive choice beats this order, by the union bound on seeing any pass. One erased probe adds at most one to a protected repetition cap.
* To **use** the favorable exponent under B, it is the rare heavy group that gives the small grid. If its position was never learned, scan all 27 candidate groups at the heavy threshold on a positive flag. The constant cost multiple does not change the exponent. If the rule itself is hidden and planning must distinguish it, the previous independent probes can be bought before entering the search. Calibration on new instances does not disclose extra bits about the actual tree.
* Even knowing the rule can fail to help if all positives are silently removed. Deleting the positives costs probability exactly $q$ per node and leaves a constant stream, hence the hidden order. If omissions are **marked** and made by a local rule of marginal probability $O(q)$, scan on a positive or on an omission. Their union has probability $O(q)$ and contains every true positive. The [LX recurrence](campaign60_driftflags.md#sufficiency) gives the same attainable saving, assuming as there that subtrees remain independent of the local test. An independently erased flag with retention bounded below also preserves that order for sufficiently large $c$. Conversely if retention decays as $j^{-\eta}$, $\eta>0$, then even giving all retention masks in advance cannot improve the hidden exponent. On a target's ancestor chain the probability of any retained positive above $j_0$ is at most $\sum_{j\ge j_0} c j^{-1-\eta}$. Exclude these events at arbitrarily small total cost. In the retained zero case the old guessed-absence calculation applies, and unretained nodes have no new flag. Bounded bottom levels have bounded charge per start. This is an exponent statement for the independent model. A deliberately coded mark can reveal additional tests and is outside this last converse.

As finite controls set $q=t^{1404}$. The three exposed probabilities are $t^{52},t^{702},t^{27}$. The [archive](../artifacts/campaign61/renewal_references.json) evaluates the equal-prior binomial decision error with the **extra bit alone**, $t=15/16,11/12$. The first counts at or below .10 are 46 and 148 heavy, 27 and 35 light, 28 and 37 under independent random choice. These are numerical binomial sums and adjacent-count checks at two synthetic occupancies, without running a large gradient search.

The reverse test in [the renewal band](campaign61_renewal_band.md) uses exactly the distinction between an announced branch and an anonymous replacement. A reference at a different setting is useful only after identifying the measurement that transports across the two contexts. Here the transported quantities were a labelled gain, an effective joint multiplier and a conditional pass probability.
