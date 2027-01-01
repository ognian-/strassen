# Which gallery purchases survive an announced loss?

[Predictions](sixty/broken.md) · [Verifier](sixty/broken.py) · [Integer parameters](sixty/broken_seeds.py) · [Receipts](../artifacts/campaign60/broken.json) · [Independent chamber and QR checks](../test_composition60_broken.py)

**On either retained gallery one announced erasure costs exactly one additional product at all five probes.** With two erasures, saving a single purchase until the first lost address is announced restores the lower price. On the fresh seven, two fixed spares already attain it at the three larger probes. At zero error and zero perturbation two spares fail. Four geometric families of products explain why. Buying two products *outside* the old space can protect a twelve-product list that needs four more products if all must stay inside.

There is also a sharp date. At order six and perturbation $0.0031$, fresh buyers may install **twelve products** before learning the sign, with zero, one or two losses. No thirteenth common purchase fits the optimum. The [common omitted-direction proof](campaign60_broken_deadline.md) uses the balance relation of the actual seven.

## What fails and what can be bought

Keep the [order-five and order-six metric experiment](campaign60_calibrations_localmetric.md). Every readout row must have Euclidean error at most $10^{-3}$ in the sixteen original coefficients and sum of absolute decoder coefficients at most 100. Demand $AB$ and the four entries of every $Ah(D+tE)h^{-1}B$ over the whole gallery. Here $D=(x,-2,2,-x)$ in row order, $x=2\cos(\pi/m)$ and $E$ swaps the two coordinates. The initial products are either the seven at the identity or the thirteen actual first pivots on the specified alternating path. No old scale can be changed. One further scalar product of two arbitrary real linear forms costs one. The tariff limits gain at readout and leaves the input scales free. The exact scales of the proposed new rows are part of the certificates.

In a **fixed** installation, buy every product before any deletion. Any one or any two addresses, including new ones, can be erased. The decoder sees those addresses and the metric sign. It may use linear combinations freely. A new measurement would incur a new charge. Known sign allows the installer to choose a list for each sign. Hidden sign requires a single list. The sign of the central chamber lift remains invisible to this entire experiment.

Let $b$ be the [clean optimum](campaign60_calibrations_localmetric.md#request-and-tariff). The universal lower bound is $b+e$ with $e$ losses. Delete the last $e$ purchases. The survivors contain the starting list and must still solve the clean problem. For a policy with one paid reissue after the first announced loss, delete a new purchase first and, if needed, another new purchase second. All charges, including lost purchases, count. The small case of too few extra positions is excluded already by the clean bound and by deleting those extra positions first.

Here are **total purchases**. Each cell gives the fixed one-loss minimum followed by the fixed two-loss minimum or its certified interval. Both paths give the same bounds. The known-sign column at six applies to either sign. The five-panel already contains both signs.

| Amplitude | Retained five | Retained six known | Retained six hidden | Fresh five | Fresh six known | Fresh six hidden |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 15 / 16–17 | 15 / 16–17 | 15 / 16–17 | 12 / 13–14 | 12 / 13–14 | 12 / 13–14 |
| $1/65536$ | 15 / 16–17 | 15 / 16–17 | 15 / 16–17 | 12 / 13–14 | 12 / 13–14 | 12 / 13–14 |
| $11/10000$ | 16 / 17–18 | 15 / 16–17 | 16 / 17–18 | 14 / 15 | 13 / 14 | 14 / 15 |
| $31/10000$ | 17 / 18–19 | 16 / 17–18 | 17 / 18–19 | 16 / 17 | 15 / 16 | 16 / 17 |
| $1/16$ | 17 / 18–19 | 17 / 18–19 | 17 / 18–19 | 17 / 18 | 17 / 18 | 17 / 18 |

With **one late purchase** the two-loss minimum is $b+2$ throughout the table. Install the one-loss list. After the first announced loss reissue that product once. Even losing the reissue leaves a valid one-loss readout. For simultaneous announced losses the same price follows by replacing either lost product. With cost-free remeasurement after damage the clean list and up to $e$ remeasurements suffice. These are distinct from the fixed receipts. Keeping the thirteen versus keeping seven changes the initial bill even if repair is completely flexible.

## How long can the sign wait?

Count purchases already made when the sign is revealed. At either interior probe the hidden price exceeds the known clean price by one at six. If the total installed price is $b+e$ for known sign, the first $b$ purchases cannot be common. Erase the last $e$ to prove this. At the one-loss minimum and at the clean price, the retained deadlines are therefore exactly **13** at $0.0011$ and **14** at $0.0031$. The constructions attain these dates with unchanged earlier purchases. For two fixed losses our retained upper certificates also have those common prefixes, with one additional charge above the lower bound. We have no corresponding sharp two-loss retained deadline.

Starting with seven, at $0.0011$ the first **eight** can be common with zero, one or two losses. The latest possible date lies in $[8,11]$. At $0.0031$ the corresponding interval closes at **twelve**. The first seven and five additional products are identical for the two signs. The next product must depend on the sign by the [two-space obstruction](campaign60_broken_deadline.md). Clean certificates follow by dropping the last spare from a one-loss list. These deadlines presume a trustworthy sign disclosure. They do not substitute a price quote for a physical measurement of the metric.

## Retained tolerance boundaries

The old kernel is the space where the trace on the two exterior positions is scalar. For one or two additional trace directions take the constructions below in that kernel extended by the indicated directions. To guard one loss add one more purchase and to guard two add three. The second count gives an upper bound. The [trace-width lower test](campaign60_calibrations_localmetric.md#a-trace-is-the-complete-missing-measurement) applies after erasing new purchases.

On the symmetric panels, the clean boundary and the one-loss boundary coincide exactly. So does the boundary with two losses and one late reissue. The line of $D$ suffices up to $|t|=10^{-3}$. Put $c=x/2$, $s=\sqrt{1-c^2}$ and $q=s/\sqrt{1+c^2}$. The plane of $D,E$ suffices up to
\[
 |t|=10^{-3}/(q\cos(\pi/10))\quad(m=5),\qquad
 |t|=10^{-3}\sqrt{28/3}\quad(m=6).
\]
Above these thresholds one needs all three trace directions. The plane gain check goes out to $0.004$, beyond both thresholds. At that outer check only the gain is certified for the projected requests. The analytic error bound stops the usable interval earlier.

For a disclosed triangle at six, the last amplitude served by one trace direction lies between **0.0012727271 and 0.0012727272**. The second threshold is the positive root of $9t^2=10^{-6}(88+48t+7t^2)$, bracketed by **0.0031296128 and 0.0031296129**. The root is exact for clean traces. For the one-loss and one-late-reissue lists we certify the displayed bracket. The lower endpoints of both brackets are feasible and their upper endpoints are excluded. At the gaps themselves we make no assertion about equality to the clean optimum.

For the first bracket put $F=2\operatorname{diag}(-1,1)-\sqrt3 J$, with $J$ the positive quarter turn. At the feasible end use the line
\[
 D+\sigma\frac{27272784}{10^{11}}E-\frac{171774}{10^{11}}F.
\]
At the excluded end take the three positive-sign vectors $w_j$ in angular order $0,120,240$ degrees. Apply the [normalized triangle test](campaign60_calibrations_localmetric.md#the-first-tolerance-threshold). The convex combination of $w_j/\sqrt{\|w_j\|^2-10^{-6}}$ with numerators $47619000,26084007,26296993$ over $10^8$ has squared length strictly below one. The checker rounds each denominator down at $10^{-22}$ and verifies all mutual pairings are positive, so this is an upper bound. Reversal exchanges the signs. For the second bracket, at its lower end $t_0$, take
\[
 H_1=D-t_0\sqrt3 F/6,\qquad
 H_2=E-\frac{2\sigma}{2\sqrt3-\alpha t_0}(F-\alpha D),
 \quad \alpha=\langle D,F\rangle/\|D\|^2.
\]
The common first product uses just $H_1$. The clean normal calculation excludes the upper end. In each case feasibility propagates downwards. The centre is the mean of the panel and smaller panels interpolate to that mean, preserving both gain and error by convexity.

**Realization.** For a chosen trace space buy
\[
 X\otimes Y,\qquad Y=Z^T\operatorname{adj}(X),\qquad
 Z\in\operatorname{span}(I,H_1,\ldots,H_p).
\]
The exterior trace is $(YX)^T=\det(X)Z$. The [integer lists](sixty/broken_seeds.py) give the four entries of $X$ and then the mixing coefficients of $Z$. In the full case use the two matrix units off diagonal and the signed diagonal. The explicit scalar normalization is in [gallery_offer](sixty/broken.py). For each requested diagonal entry subtract the least-norm lift of its orthogonal trace error, with half on each diagonal block. The loss tests solve for that projected target exactly. The largest certified gain is below 89. Independent measurements in the original coordinates check both visits and every chamber. No assertion about a universal gain lower bound follows from a failed numerical fit.

## Escaping the eleven-dimensional space

The [four-conic proof](campaign60_broken_conics.md) gives a sharper control on the two small fresh probes. Keeping all purchases in the eleven-space $S$ of the seven and $ADB$ forces the prices **12 and 16** under one and two losses. At zero perturbation and zero error the unrestricted two-loss price is **14**, even when keeping the twelve of the one-loss solution. Fourteen is still necessary at zero perturbation up to tolerance $10^{-12}$ and gain 100. At $10^{-3}$ the unrestricted lower bound remains thirteen.

Two different fixed constructions attain fourteen. Both read $AB,ADB$ exactly and can ignore the perturbation at $1/65536$.

1. **Keep the twelve.** Add two rank-one products outside $S$ whose sum lies inside. Their complex projections in the notation of the conic proof add to $10(1-pq)M(a,b,d)$. To generate them, write $M=L+\gamma H$ with real matrices $L,H$. Split $M$ by the two columns of $\left(\begin{smallmatrix}1&p\\q&1\end{smallmatrix}\right)$ and the two corresponding rows of its adjugate times $M$. Multiply the columns by $r+s\beta$ and $t+u\beta$ respectively and divide their paired rows by those factors before going back to real coordinates. Here $t$ is a local coefficient of the split. The tuples $(p,q,a,b,d,r,s,t,u)$ are $(-2,3,1,1,0,-3,-3,1,-3)$ and $(-1,3,-2,-2,4,3,1,-4,-2)$ at five and six. The checker tests 90 pairs in the enlarged twelve-space. Losing both external products leaves the entire original list. The largest gain is below 87. In the relation of the twelve, divide the coefficients of the virtual sum by the relation coefficients. All twelve labels must be distinct, since any collision would leave two original erasures unrepaired. A single legal purchase inside $S$ cannot achieve this.
2. **Change the supplements.** Extend $S$ by $E\otimes(2I+E)$ and choose seven further rank-one purchases from the resulting twelve-space, starting again from the original seven. For a fixed left factor $X$, annihilating the four missing directions is a homogeneous four-by-four system for the right factor. Along each specified pencil $C+zH$ its determinant is quartic with known roots at $0,1,\infty$. Write $v,w$ for its values at $-1,2$. A fourth point is $(w-v)C-(2v+w)H$. The verifier checks the three old roots and obtains the right factor from a nonzero vector of signed minors. The same procedure with centre $D+(t/5)E$ and the eighth product fixed in advance works for the disclosed $0.0011$ panel, using six further purchases. The opposite sign reverses both address orders.

For the other interior probes, numerical searches suggested left and right factors meeting the relevant missing-space conditions. For the fresh signed fourteen-space, requiring both sets of two normal equations leaves four equations in the right factor again. Pencils and reversal pairs gave the five common products. The final factors in these tests are rational numbers. The proof uses the actual rounded purchases and the error on each readout, without assuming the rounded products stay on an ideal algebraic locus. At six the tightest squared-error certificate is $999388\cdot10^{-12}$ on the known larger probe. At $1/16$ both orders have full-rank exact readouts under every deletion. The same certificates give exact recovery at all amplitudes with that larger budget. Clean lower bounds at the fresh probes pass to all these loss tests by deleting the newest products.

## When to name the spare

On the twelve-product conic list, preselect one of the four in-space spares after learning the **type** of the first loss. Each spare is the fourth point of its own conic in the sixteen-purchase control. The verifier checks all $12\cdot12$ ordered fault histories at each order, allowing the spare itself to fail. The gain is below 44. Four choices are necessary even if both failed positions are known for the exact task. Two losses on a single conic force a replacement on that very conic. The remaining ten together with a successful replacement would have to span $S$, since ordinary multiplication recovers the missing old coordinates. Thus an exterior replacement cannot help. This lower argument also works at the stated tolerance if the spare menu is confined to $S$.

The reverse test on the [70 fixed dimension readings](campaign60_broken_return.md) gives a different answer. With Jones supplements, **23** are needed in advance. Saving one purchase for after learning the first loss brings the bill to **22**. For the specified 21 anchors, a minimum menu of **seven** then shrinks to **two** if both losses are learned before choosing the final setting. The two outside products above were found by bringing that calculation's distinguishing-label test back to the real gallery. Both problems have one unit of saving from a late choice at zero error, yet the need for the second address differs.

## Verification and limits

Run `python -B -m composition.sixty.broken --out /tmp/st60/a/broken.json` and independently repeat with the second directory. The [tests](../test_composition60_broken.py) use direct conjugation and QR on the named surviving product lists. The archive checks 3,312 retained masks, 1,566 main fresh masks and 708 further fixed or ordered controls. A two-loss retained upper list has one more survivor than its working dimension. The archived bit set chooses which rows to read. The numerical choice is verified afterwards with exact integer bounds.

Products and targets are rounded down at $2^{-34}$, using integer square roots in the quadratic fields. Candidate decoder coefficients are integers times $2^{-34}$. The verifier splits entries at their lowest thirteen bits to obtain outward component residuals at $2^{-42}$, then includes the input and target rounding costs. Approximate rows are checked directly by summing upper squares. For exact targets in the known common space write $M$ for the surviving basis. A rounded right inverse candidate $R$ with $\|I-MR\|_\infty<1$ gives a right inverse with norm at most $\|R\|_\infty/(1-\|I-MR\|_\infty)$, using maximum absolute row sums. Multiply the residual by that inverse and add the resulting correction to the candidate decoder. Membership of the exact target in the span ensures this corrects the whole row. The additional norm is included in the certified gain. Candidate optimization is unnecessary for replay.

An exploratory two-loss optimizer used the wrong transpose in the trace chart. That run was stopped. A separate interpolation of conic factors failed the span check. The final tests use the corrected trace formula, the exact quartic intersections and independent physical readouts. None of those exploratory failures is a lower bound. Open cases include the retained two-loss intervals, the unrestricted fresh small-probe two-loss gap at $10^{-3}$, the exact smaller fresh sign deadline, and the continuous fresh boundary between probes. The next direct test is to fit the retained two-loss lower price with the original thirteen scales held fixed, tracking the first pair whose gain forces a change. In the other direction, test whether another set of 21 integral anchors lowers the seven-setting intermediate price.
