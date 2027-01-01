# More first hits at intermediate spacing

[Prediction](campaign64_observations_forecast.md) · [Earlier equivalence](campaign63_observations_guard.md#exactly-what-the-mean-spacing-conjecture-would-require) · [Finite test](sixtyfour/observations_guard.py) · [Counts, ages and integer lifts](../artifacts/campaign64/observations_guard.json)

Write $b=3/2$, $B=\log_2 b$, $L=1+B$, $g=\log_2\varphi$, $a=B+g$ and $r=b\varphi$. Keep the two open ends, arithmetic guard one and the ban on adjacent odd displacements after disclosure. For $B\le\alpha\le L$ define
$$
              c(\alpha)=B+g(\alpha-B).
$$
At spacing $2^{-\alpha f}$ the first-hit set contains $\Omega(2^{c(\alpha) f})$ separated points. Moreover they can be used in both directions. At deadline $n=\lfloor(1+L)\alpha f\rfloor$ the log number of guarded continuation languages is at least
$$
                  2c(\alpha) f-O(\log f).
$$
At the mean spacing $\alpha=a$, the packing exponent is therefore at least **1.06693433**, and the two-end bound **2.13386867** bits per unit future. Using the full ternary spacing on a shorter horizon gives only $2a^2/L=2.06486138\ldots$. The target of $2a$ remains open. In particular this improvement below the sufficient deadline does **not** lower the full-rate sufficient coefficient 4.09707 as predicted.

## Fill a prefix with one physical parity

Put $p=\lfloor (L-\alpha)f\rfloor$. Use $p$ even steps, followed by a guarded suffix, reserving bounded initial and terminal overhead. Such words cost at most a constant times
$$
                       b^p r^{f-p}=2^{c(\alpha) f+O(1)}
$$
inverse paths to a specified endpoint by the [uniform bound per string](campaign61_observations_transport.md#from-an-average-to-a-uniform-bound). The same bound with the actual scheduled lengths works on every subinterval of the dates. Each forced-even date contributes $b$ and each free guarded date $r$ in this product, within constant factors for the bounded number of stretches.

The $p$-fold even map has $O(b^p)$ continuity intervals. Sum the inverse bounds to the two clips over all first discontinuity ages. The lengths of their image intervals sum to $2b^p$ by the constant slope. So $\Omega(b^p)$ of them have length bounded below by a positive constant. A fixed sufficiently fine finite grid therefore provides one open window in the interior with a fixed margin on both sides, covered by that many images. Pull back the **same** directed suffix cuts through those branches. There are $\Omega(r^{f-p})$ cuts in that window leading strictly to zero and then to a prescribed first clip. This uses the [fixed window construction](campaign61_observations_transport.md#exact-one-sided-cuts-in-any-fixed-interior-window) before its initial two zeros. Equivalently go from a smaller point in the window by a fixed even path to a first cusp, then use an odd move to zero and a bounded number of zeros before inserting the unrestricted guarded core by inverse continuation. For a bounded suffix one fixed path and padding suffice.

Within a single branch the spacing is at least a constant times
$$
                   b^{-p}3^{-(f-p)}=2^{-\alpha f+O(1)} .
$$
Across branches the margin gives at least a constant times $b^{-p}$. Prepend the fixed transport into either LXI window, starting with two zeros, using a fixed number of zeros after any odd. This preserves separation up to a constant. Allow a fixed loss of even or suffix dates at either endpoint of the range for this overhead. Keeping a fixed stride gives spacing at least $2h$ for $h=2^{-\alpha f}$. This applies simultaneously to right lower tests and left upper tests in the original disjoint windows with gaps between $1/32$ and $1/16$.

## Why this sparser family still survives the past

The [previous lattice estimate](campaign63_observations_guard.md#why-an-exceptionally-dense-set-of-failures-freezes-the-slope) charged an age $t$ by $O(f2^t)$ possible extensions in place of about $r^t$. It would fail if applied literally to the new even stretch, since $b<2$. Here is the refinement.

First allow $O(\log f)$ extra dates. Use $k=\lceil\alpha f+90\log_2 f\rceil$, $M=h2^{k-1}$. On a right cell of length $h$ above $N/3^F$, $F=f-1$, test the odd numerators over $2^k$ coming from $+1$. As before require lower clearance $\delta b^{-t}$ at age $t$ with $\delta=1/16$. Through age $60\log_2 f$ this loses at most $(\delta+1/2+o(1))M$ in each cell. Beyond $\theta f$ with $\theta=0.34\alpha$, the total loss of entire cells is $O(h^{-1}b^{-\theta f})=o(2^{cf})$. Indeed $\alpha-c=(1-g)(\alpha-B)<B\theta$ throughout the range. Also $\theta< B\alpha$.

At any remaining age causing at least $M/(5f)$ failures the same lattice rectangle and area comparison gives $O(f)$ possible slopes across all the cells, each requiring
$$
    \|A2^tN/3^F\|\ll f b^{-t},\qquad
                   0<|A|\ll f h^{-1}3^{-t} .
$$
The earlier proof applies since $k-t$ grows linearly and $h^{-1}\ll3^F$. Set $s=v_3(A)$, $u=\min(t,F-s)$ and $l=F-s-u$. Then $u=t-O(\log f)$. Freeze the last $l$ digits so that $N=N_0+3^l z$. The condition restricts $2^t(A/3^s)z$ modulo $3^u$ to a cyclic interval of length $O(f2^t)$.

Choose $v=\lceil\log_3(K f2^t)\rceil$ with constant $K$ larger than that length factor. **Within the cyclic interval reduction modulo $3^v$ is injective**, since $v\le u$ here. The multiplier is a unit. Each next $v$ backward digits fixes $z\bmod 3^v$ and hence the whole $u$-digit extension. This uses the [consecutive choices rule](campaign63_observations_guard.md#send-the-slope-back-through-the-ordered-cuts) at a known strict terminal position. There are at most three consecutive allowed integer digits before gating and reduction of the numerator at each step distinguishes them. Finally resume the ordinary inverse count on the remaining $s$ dates.

Thus instead of buying all $O(f2^t)$ extensions we charge the true schedule on the first $v$ dates of that backward block. The saved $u-v$ dates cost at least $b$ each regardless of their location. Since $|A|\ll f3^{F-t}$, we have
$$
          u-v\ge (1-1/L)t-2\log_3 f-O(1).
$$
Per slope this leaves $O(2^{cf} b^{v-u})$ possibilities. Summing over the slopes and intermediate ages loses $o(2^{cf})$ cells. This is the same simultaneous obligation as in [the fixed evaluation tables](campaign64_observations_dates.md). A count of possible values is weaker than identifying the positions where each can be supplied.

For each remaining right endpoint apply the left construction of LXIII with $j=\lceil\alpha f+kB+4\log_2 f\rceil$. Through $\theta f$ steps the dyadic clip separation is greater than $2\delta b^{-k}$ by $\theta< B\alpha$. Later ages again lose $o(2^{cf})$ full cells by the same count. The [actual lift](campaign61_observations_transport.md#fitting-the-past-to-the-cuts) now uses $1+j+k$ dates. To remove the logarithmic overhead, build at horizon $f-C\log_2 f$ rounded down for a sufficiently large constant $C$, pad the tests at zero immediately before the final odd digit, and use initial idle dates on the past. The original boundary and both directed tests survive. This costs $O(\log f)$ in the exponent.

The finite panel stores ages six through twelve, applying the even stretch directly to the whole cut set, before fixed-window trimming. At twelve it has 1,333 restricted cuts, all retained at numerator spacing 32. The unrestricted greedy packing there has 5,257. These counts do not estimate the asymptotic optimum. Each available small window contributes a checked strict path for both signs. The original rescue tests through age five, opposite integer lifts and both lock tariffs are replayed. A remaining test is whether many different parity prefixes can share the same target window while keeping this spacing and the same slope restriction.
