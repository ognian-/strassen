# Identical sign and change powers, different compass means

[Prediction](fiftyseven/higher.md) · [Balanced census](fiftyseven/doublepower.py) · [Data](../artifacts/campaign57/doublepower.json) · [Return calculation](fiftyseven/tenth.py) · [Pressure modes](../artifacts/campaign57/tenth.json) · [Mixing of harmonic terms](fiftyseven/fifthprice.py) · [Prices and signs](../artifacts/campaign57/fifthprice.json) · [Cancellation theorem](campaign57_nocancel.md) · [Walks](campaign57_fourmarks.md) · [Mixtures](campaign57_mixtures.md)

Take the [same complex maps and angular mean of the dimension](campaign56_compasspairs.md). Among balanced unit signs with identical cyclic powers of both $\sigma$ and $\tau_i=\sigma_i\sigma_{i+1}$, the first possible mean difference is **degree ten**. It occurs on ten steps under reversal and already at eighteen steps if different unoriented necklaces are required. The shortest example with a nonzero fifth-order correction to that mean has length 22. In every comparison both last physical steps are $-1$.

| Length | Left and right codes | Triple sums | First difference at angle zero | Mean log-pressure difference at 10 | Mean dimension difference at 10 |
|---:|---|---|---:|---:|---:|
|10|55, 59|$-4,-4$|7|$-0.697022$|$-0.100559$|
|18|5839, 6767|$-4,-4$|7|$2.828818$|$0.226729$|
|22|104119, 153295|$-8,0$|5|$10.383743$|$0.974837$|
|32|interlaced 16|$8,0$|5|$3.245015$|$0.285214$|

Codes read low bit first, a one for $+1$. Thus the first words are `+++-++----` and `++-+++----`. The last line has a direct construction below. Decimals display exact signed calculations. The code records rational Fourier coefficients and brackets $\log 2$ by its positive series in odd powers of $1/3$. A seventh-order split at a single angle is compatible with agreement of all means through nine.

## The conversion cost

Write $P_j(s,\theta)$ for the coefficient at order $j$ of the log growth over a whole period, after subtracting the base pressure. Set $G=n\log2$, $B=\sum_i\sigma_i\sigma_{i+1}\sigma_{i+2}$, and write bars for angular means. For the two locked power lists the exact formula is
\[
     G^2\,\Delta\overline{d_{10}}=
       G\,\Delta\overline{P_{10}(1)}+
                        \frac{2187}{2048}\Delta(B^2).
\]

Here are the additional checks needed beyond the [degree-eight analysis](campaign56_compasspairs.md). Work at general $s$ near one, $a=s/2$. In the [inverse transfer](campaign55_pressure.md#direct-inverse-branches-and-the-fifth-and-sixth-orders) a contribution with $p$ positive and $q$ conjugate events returning to harmonic zero is an equality of sums of $p$ and $q$ powers of two. Its sign uses just the odd multiplicities of times. The condition still holds on multiplying terms for the logarithm. Common time shifts are summed over the word. The same finite-order convergence argument as in LVI applies with cutoff ten. At fixed degree only finitely many harmonics and radial moments contribute, every nonzero surviving harmonic dies under sufficiently many empty halvings, and the zero-mode positive radial orders contract by at least a factor two. The normalization removes the constant term. Thus the summed logarithmic coefficients computed on the periodic solution are the limiting log coefficients per period. We use the small-perturbation pressure expansion of LV, with no numerical extrapolation in radius.

The second coefficient is constant in compass, the third vanishes by balance and the entire fourth agrees. At order five, three powers against two leave a single odd time. For two distinct powers split one on the three-term side. For equal powers use the half and two quarters. Four against one give four quarters or a half, a quarter and two eighths. Only the latter gives a nonvanishing sum, at three consecutive odd times. Its successive charges are $(2,1,1,-1)$. The intermediate radial exponent and harmonic are both two. With the opposite orientation included,
\[
   P_5(s,\theta)=b(s) B\,(e^{3i\theta}+e^{-3i\theta}),
       \qquad b(s)=a^2(a+1)^3/2.
\]
There is no disconnected term with these four site multiplicities, since the single negative charge requires the entire positive sum.

The entire sixth coefficient is common. For three powers against three use the LVI pair argument. For four against two distinct powers, two successive splits either split both originals once or split one twice, leaving at most two odd positions. For a repeated power on the two-term side use the four-term expansions above. Five against one gives three possible multisets of fractions of the original power. They are a half and four eighths, three quarters and two eighths, or a half, quarter, eighth and two sixteenths. The first two cases leave a pair. The last gives exactly four consecutive odd dates, measured by $\sum_i\tau_i\tau_{i+2}$. These arguments include coincident residues on short cyclic records.

At degree eight the **mean** agrees at every trial $s$ by the two power lists. All odd means vanish under compass reversal. In the pressure-zero equation the only differences that can contribute to degree ten after averaging come from $P_{10}$ itself and $P_5'P_5$. An order-eight term can couple only to the compass-independent second order. Order seven would require the missing third order. The remaining even products through six are common as functions of $s$ and compass. Since $b(1)=27/64$ and $b'(1)=81/64$, averaging the fifth product gives $2b(1)b'(1)=2187/2048$. The order-five correction therefore has the same value $2187/32$ in both of the last two rows. A change of global sign alone would have no effect on this price.

## A construction from the degree-eight obstruction

Let $u,v$ be the first old 16-step pair. Orient $v$ globally so that both alternating sums agree, possible by equality of the ordinary powers. Send each $u_i$ to $(u_i,(-1)^i)$ and do the same for $v$. Both new words are balanced. At even lags the new ordinary correlations follow from the old ones, and the odd lags use just the matched alternating sum. The two kinds of neighboring products are $(-1)^i u_i$ and $(-1)^i u_{i+1}$, so their correlations also agree. Yet the new triple sum is $\sum_i (-1)^i u_i u_{i+1}$ since the other half sums to zero. Consequently its square difference is exactly $\sum_h(-1)^hD_h=64$ from the original changed lags. This gives a way to send a detected eighth-order obstruction into the first nonlinear correction after both lists have been made equal.

## Exhaustion and controls

Generate balanced necklaces by extending a periodic prefix with its next bit or, at a zero, with a one starting a new prefix. At the end keep lengths divisible by the prefix period. Compare the canonical code with all rotations of its complement. For each size the sum of the orbit sizes is checked against $\binom{n}{n/2}$. A shift cannot change the cyclic pressure, and negation just rotates the compass by $\pi$. The comparison therefore covers all balanced words for the mean. Reversal is tested separately.

| Length | Orbits | Sign power lists | Joint lists | Unequal change-power pairs at common sign power | Maximum $|D_h|$ |
|---:|---:|---:|---:|---:|---:|
|16|415|254|257|3|16|
|18|1,367|701|761|60|16|
|20|4,654|2,377|2,510|135|16|
|22|16,080|7,944|8,335|400|24|
|24|56,450|25,220|28,828|3,958|32|
|26|200,170|95,910|101,085|5,319|32|

There are no unequal change-power pairs at common ordinary power through length fourteen. The joint classes have no two distinct orbits before ten. Up to sixteen coincidences between distinct orbits are reversals. The first non-reversal and the first unequal squared triple were then tested directly with the transfer. Each unequal change-power difference through 26 has nonzero full eighth weight, also predicted by the [amplitude theorem](campaign57_nocancel.md). The archive includes the closest nonzero pair at each length, the exact gap, a basis of differences across the population, and one within a largest-rank ordinary power class. Full angular modes through ten were calculated for the displayed examples only.
