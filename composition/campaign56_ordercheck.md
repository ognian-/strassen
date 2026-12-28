# Which data decide the first compass mean?

[LV pressure recurrence](campaign55_pressure.md) · [Calibration](fiftysix/ordercheck.py) · [Coefficients](../artifacts/campaign56/ordercheck.json) · [Eighth order](campaign56_compasspairs.md) · [Checks](../test_composition56_compasspairs.py)

For periodic complex velocities $w_j$ with the same cyclic power compare the compass **average of the dimension**. Fix the return length $n$, $g=n\log2$, $E_j=|w_j|^2$, $B=\sum w_j^2\overline{w_{j+1}}$. Write $\Delta$ in the order of the two supplied lists. Their second terms agree. Odd compass means vanish. The first possible difference is
\[
  \Delta d_4=\Delta H(1)/g,
\]
where $H(s)$ is the first two lines of [LV's fourth coefficient](campaign55_pressure.md#fourth-order-on-the-circle), computed from the cyclic power of the energy. Thus even a full velocity power need not force a common fourth coefficient. Distinguish the old AB versus BA and AABB versus ABAB calibration cases, which test the quartic calculation on the actual chord whether or not the velocities have equal power.

If this fourth difference vanishes, let $L$ be the constant compass mode of the sixth log-pressure coefficient at $s=1$, and $A=\tfrac14\sum E_j$. Then
\[
    g^2\Delta d_6=g\Delta L+A\Delta H'(1)+\tfrac{21}{128}\Delta|B|^2 .
\]
Indeed at the pressure zero the sixth order includes the sixth pressure term, the derivative of the fourth coefficient with respect to the dimension parameter multiplied by $d_2$, the third coefficient's derivative times $d_3$, the second coefficient's derivative times $d_4$ and half its second derivative times $d_2^2$. The last two cancel on averaging in the difference. The third term uses $c(s)\Re(e^{i\theta}B)$ with $c(s)=(s/2)^2(1+s/2)$. The angular mean of the squared real projection is $|B|^2/2$, and $c(1)c'(1)/2=21/128$. Keeping a single compass value can introduce even earlier changes.

In particular, matching the energy power and $|B|^2$ leaves exactly $\Delta L/g$ at degree six. For Gaussian integers the two terms in the displayed formula, the multiple of $g$ and the remaining rational, can vanish jointly only if both are zero, by irrationality of $\log2$. This gives a finite exact test through degree six using LV's harmonic and radial moments and ordinary sums. On all eight closed pairs of the two LV necklaces, both auxiliary tests pass and $\Delta L$ is nonzero. The two quartic controls and these eight sixth-order values are checked against the earlier exact coefficients, with one closing step throughout.

Real balanced unit signs give another cancellation, now by the binary carries of angular exponents. The [eighth-order formula](campaign56_compasspairs.md) and its [integer-preserving test](campaign56_slotguard.md) isolate a four-position reading. These criteria classify the first split through the specified orders. If all these tests vanish, no equality to infinite order follows.
