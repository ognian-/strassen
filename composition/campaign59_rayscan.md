# LIX · What a pair of threshold bits forgets

[Prediction](fiftynine/rayscan.md) · [Calibration and starting inverse](context/green.md) · [Physical charts](campaign59_charts.md) · [Exact generator](fiftynine/rayscan.py) · [All receipts](../artifacts/campaign59/rayscan.json) · [Independent replay](../test_composition59_rayscan.py)

In two adjacent observations keep only the membership bits, with independent conditional ball draws and the **same random threshold** transformed by a known factor for the second test. The answer changes fundamentally with the population. For a finite unknown law, a single installed distribution of thresholds works. For continuous laws even all slopes together can miss an entire direction with both marginal laws known. At the five-site installation, keeping just **one bit** about the threshold cuts a sufficient number of settings from sixteen to eight and greatly reduces error amplification.

## A finite menu theorem with unknown sites

Use inverse powered scales $i,j\ge1$ and thresholds $x,\min(kx,1)$ in the same powered coordinates. Conditional double misses have probability $(1-ix)_+(1-kjx)_+$. The single-law receiver uses $x=2U/(1+U)$ with uniform $U$ on the unit interval. Write $H(k)$ for the unconditional double-miss probability. On crossing a ratio $r=i/j$ a cell of mass $m$ begins contributing
\[
        \frac{2jm(k-r)}{k^2(2jk-1)^2}
\]
to $H''(k)$, by the [boundary calculation](context/green.md#a-single-law-for-unknown-finite-supports). Knowing this rational function on a nonempty interval identifies the new sites. The pole sites $1/(2j)$ give $j$, the change divided by $k-r$ and scaled gives the masses, and the common root gives $r$ if the ratio was unknown. More explicitly the principal part at each pole of the change in $k^2H''$ has simple coefficient $m/(2j)$ and double coefficient $m(1/(2j)-r)/(2j)$. The simple coefficient is positive.

**Probability readings alone suffice.** Suppose each candidate has at most $N$ atoms. All ratios lie in a known compact interval inside the positive half-line, padded at both ends by $\delta>0$ with left endpoint still positive. Distinct ratios in each candidate are separated by at least $\delta$. No sites, multiplicities or marginals have to be disclosed. A regular mesh over the padded interval with spacing strictly less than $\delta/(3(4N+3))$ determines the entire law from exact **values** of $H$, with no derivative oracle.

To prove this, merge the knots of two candidates with the same mesh data into clusters across gaps less than $\delta/3$. Every cluster contains at most one ratio per candidate since three consecutive locations with both gaps that small would repeat a candidate. In each open interval between clusters and each end interval there are at least $4N+2$ distinct mesh points. Rolle's theorem gives at least $4N$ roots of the difference of the two second derivatives there. Clearing the common $k^2$ and at most $2N$ squared linear denominators leaves degree at most $4N-1$. There are no active poles on the interval. The rational expressions coincide identically. Take the difference of the continuations from each side of a cluster. The principal parts above recover the same occupied sites and masses on both sides of the comparison. A cluster with no counterpart cannot pass.

This determines a theoretical inverse, even for sites outside a prescribed alphabet. Exhaustive fitting over the constrained measures would have at most one answer. A finite **numerical** implementation appears below for a dictionary. Neither argument grants stable numerical extrapolation from an arbitrary unknown law.

The separation condition matters for a preset finite menu. Fix one $j$ and choose five distinct $i$ with ratios strictly inside a common gap of this menu. Above the gap every reading at fixed $j$ is affine in $i$. Below it the whole curve is affine in $k$, hence uses just two further functions of $i$. The four rows including mass and first moment have a nonzero signed kernel on those five columns. Its normalized positive and negative parts are distinct probabilities on at most four sites each. This example does not grant knowledge of the varying marginal. Also any positive error tolerance loses exact detection of sufficiently small atoms by convex mixing.

## A smooth counterexample even when the marginals agree

Use a nonzero smooth nonnegative bump $g$ supported strictly inside $[4,5]$. Set
\[
 F_1(t)=g(2t)-g(3t),\quad F_2(t)=g(3t)-g(t),\quad F_3(t)=g(t)-g(2t),\qquad
 f_a(t)=\frac{d^2}{dt^2}[(2t-1)^2 F_a(t)].
\]
Place the signed density $f_a(i)\,di$ on column $j=a$ for $a=1,2,3$. All supports are strictly above one. The column masses vanish by integration by parts. The row densities sum to zero. At an arbitrary fixed column the change in $k^2 H''(k)$ is
\[
    \frac{2}{(2jk-1)^2}\int_1^{jk}(jk-i) f_a(i)\,di = 2F_a(jk)
\]
when $jk>1$, and zero otherwise. The sum over $a$ vanishes because the dilations commute. Thus the whole change in $H$ is affine. It tends to zero at infinity, so it vanishes everywhere. Both single-bit laws already agree by equality of the marginals, and this fixes every pair of bit probabilities.

For a **smooth joint density** average the same construction at $j=a\beta$ over a smooth probability bump in $1<\beta<1.1$, with the very same $f_a$ on the first coordinate. The proof replaces $k$ by $\beta k$, retaining exact cancellation. The three column strips are disjoint so the perturbation remains nonzero. Add and subtract sufficiently small multiples about the product of two copies of a smooth density strictly positive on the compact supports. This realizes distinct physical stationary two-date laws with both marginals identical. It need not preserve reversibility. This obstruction concerns the **averaged pair** at each chosen slope. Longer trajectories need a separate comparison.

Conversely, recording $x$ resolves the ambiguity. The joint law discloses the conditional double-miss function on almost every $x$ at any fixed $k$. By continuity, a countable dense list of slopes gives the full rectangular surface. Successive second derivatives in the sense of distributions then give the joint distribution of the knots $(1/i,1/j)$ with known positive weight $ij$. This is a population inverse, leaving an independent price for retaining threshold precision.

## The original two alternatives on a common bill

Use increasing state labels, reversing the input order in the [earlier five-state test](campaign59_replies.md). Keep the sign through the trial, draw a fresh state from the uniform stationary law at its start and two fresh conditional points. For a uniform random powered threshold the positive and negative chains each give movement $281/3000$ and joint hit probability $1993/3000$ at the same threshold. They have the same complete pair law, even on recording that threshold. Scaling the second threshold by two gives a joint-hit difference of $-23/540000$.

Write $A(x)=(1-4x)_+-(1-5x)_+$ and $B(x)=(1-3x)_+-2(1-2x)_++(1-x)_+$. The signed difference equals
\[
 -\frac1{50}\int_0^1[A(x)B(kx)+B(x)A(kx)]\,dx .
\]
Both functions are nonnegative, with open positive intervals $(0,1/4)$ and $(1/3,1)$. The exact blind interval is $3/4\le k\le4/3$. The answer changes strictly **after** crossing its endpoint.

For $k>1$ set $D(k)=\int A(x)B(kx)\,dx$. The derivative compares three times the integral of $xA(x)$ on $1/3<kx<1/2$ against that on $1/2<kx<1$. After substituting $u=kx$, the ratio of the two densities $A(u/k_2)/A(u/k_1)$ on their common support is nondecreasing in $u$ for $k_2>k_1$, by the two linear pieces. Newly occupied points appear on the right. Thus the derivative crosses from positive to negative just once, allowing for the initial blind interval. On $5/2<k<4$ the derivative is $7/(54k^3)-3/800$. The maximizer is $(2800/81)^{1/3}$. Shrinking is better when permitted. At $1/k$ the response magnitude is multiplied by $k$ by change of variable. On the shrinking side the derivative of $\int B(x)A(kx)\,dx$ is $5G(1/(5k))-4G(1/(4k))$ with $G(t)=\int_0^t xB(x)\,dx$. The same single-crossing argument applies since $B$ has two linear pieces with nonincreasing logarithmic elasticity. On $1/4<k<2/5$ one has $G(t)=-7/108+t^2/2-t^3/3$ at both cutoffs. The maximizing slope solves $700k^3+270k-81=0$ there. These optimize **one probability gap**. The saved four-outcome laws also price the optimal randomized verdict by minimizing the Bayes success over the breakpoints of the prior.


At slope $257/1000$ the absolute gap is .0004768565, above .0004759259 at $1/4$. Yet minimax success is **lower**, .500454245 against .500457882. A resolution chosen by the size of one contrast can reverse a real decision.

**Two membership calls, one independently started pair.** Compare joint-hit probabilities at absolute readout error $10^{-5}$. Distinct closed errors separate exactly when the gap exceeds twice the error. The prescribed rectangle $(1/5,1/2)$ wins by .002, the uniform path at 2 by .0000425926, and the shrinking path at $1/4$ by .0004759259. They all separate. At the [displaced Euclidean control](campaign59_charts.md#a-geometric-way-to-implement-a-mixture) the difference lies strictly between $-4941642$ and $-4941640$ in units of $10^{-12}$. Even perfect knowledge of this small nonzero gap cannot overcome the stated readout error on that probability. In the full two-bit experiment all four signed probabilities differ by the same absolute amount, since both marginal laws agree. In particular with one actual pair the undisclosed-threshold designs have equal-prior success $1/2+|\mathrm{gap}|$. The fixed point has minimax $271/540$ by the [independent two-reply calculation](lix_pilot/tetrahedral.md). With a common budget $N$ of independently restarted pairs an empirical joint-hit error $e$ has failure probability at most $2\exp(-2Ne^2)$, irrespective of placement. This is a conservative sufficient budget and leaves the exact four-reply restart question to its established experiment.

To obtain the displaced gap, scale the chart by eight. Intersect the sampled ball of radius $R=i^{-1/4}$ with the test ball of radius $r=1/2$ at displacement $d=8/25$. Containment gives a conditional hit $ir^4$. Otherwise cut at $a=(d^2+R^2-r^2)/(2d)$. The hit is $C(a/R)+ir^4 C((d-a)/r)$ where
\[
 C(x)=(\arccos x-x\sqrt{1-x^2}(5-2x^2)/3)/\pi.
\]
Integrating the cross-sectional three-ball volume gives this unit four-ball cap. Use both conditional vectors on the original Markov law. Interval arithmetic with 35 decimal digits brackets every quoted number. The direct rectangle needs two public settings. The displaced test needs the known centre and physical displacement. A ray needs one common random draw and a slope, with a second randomness cost if the two heights are physically sampled on different devices. No controller is allowed to see the random threshold after its designated retention step.

## A paid bit reduces the number of slopes and the precision loss

Keep the five sites and exact marginals, and permit every coupling. Encode a perturbation by its top four-by-four entries, completing the final row and column by marginal balance. The linear map on this chart for kernel $f$ has entries $f(i,j)-f(i,5)-f(5,j)+f(5,5)$. The [old power-law rank proof](context/green.md#one-lost-dimension-and-its-repair) predicts rank 15 at all uniform slopes. The verifier retains the exact zero vector test for $2D_2-D_1$, the complete rank and two distinct repairs. At slope one the density $2x$ gives $-1/24$ on this perturbation. The uniform unnormalized subinterval $[0,1/2]$ gives $1/24$. Adding or subtracting this signed perturbation times $1/100$ about the uniform coupling keeps all cells positive. Thus both repairs are visible on true stationary chains.

A setting draws one $x$. Retain two answer bits and optionally **one** further bit $[x\le t]$. For uniform $x$, conditional double misses are integrals on each subinterval divided by its duration. Here is a sufficient list of $(k,t)$.
\[
 (1/3,1/5),\ (4/3,3/10),\ (9/40,3/10),\ (1,1/3),
 (11/4,1/6),\ (1/2,1/2),\ (2,1/6),\ (17/24,1/2).
\]
Dropping that bit leaves rank **eight**. Keeping it gives rank **sixteen**. Each setting supplies at most two new linear probabilities since the two single-bit laws in each bin are fixed by the known marginals. Thus eight settings are necessary even with adaptive choice at the probability level. Follow the candidate settings at the independent law and perturb in the common kernel if using fewer. The same argument gives the sixteen-setting minimum without a label when a single law has full rank.

The error multiplier is the maximum absolute row sum of the inverse **including all reconstructed entries**. With the bit retained, the conditional column prices apply to separate per-bin errors. Direct prices apply to the empirical frequencies of joint bin and double miss on **all** trials at that setting. The inverse then divides by the bin probability. The resulting bounds are sharp as linear maps. The listed calls suffice for per-entry absolute error .01 with at least .95 simultaneous confidence on the ideal sampling model.

| Threshold program | Settings | Conditional multiplier | Direct multiplier | Sufficient total membership calls |
|---|---:|---:|---:|---:|
| Installed rectangles | 16 | 256 | 256 | 67,758,981,120 |
| First 16 mixed slopes | 16 | 85,677,461.87 | same | $7.590\times10^{21}$ |
| Refit mixed slopes | 16 | 216,587.11 | same | $4.851\times10^{16}$ |
| Refit pure and double-density choices | 16 | 113,467.16 | same | $1.332\times10^{16}$ |
| One bit of the uniform threshold | 8 | 4,265.94 | 10,709.95 | 59,296,929,830,560 |

The mixed density is $(1+2x)/2$, implementable by a fair coin choosing a uniform or a square root of a uniform variable and withholding the coin. The fourth row selects either $1$ or $2x$ at installation. The fifth uses one uniform draw per trial and one bin test. All slopes, exact norms and unrounded ceilings are in the [receipt](../artifacts/campaign59/rayscan.json). For $m$ settings and direct multiplier $L$ use $N=\lceil(6.462/2)(100L)^2\rceil$ independent pairs per setting, hence $2mN$ calls. The union bound uses 16 probabilities and $\log640<6.462$. Calls are counts under a confidence guarantee, not a measured runtime. If charged a finite grid for generating the powered threshold, midpoint discretization at $B$ bits changes each direct probability by at most $(5+5k)2^{-B-1}$ by Lipschitz continuity under the same bin, plus $2^{-B}$ for a single straddled uniform bin. For a nonuniform target law this bound rounds the powered value *after* applying its distribution. To include this actuation error subtract the stated bound from the available probability tolerance before allocating calls.

The refit used numerical volume and coordinate exchange to propose candidate lists. The verifier works only with the resulting rational menus, applies the inverse to every basis column and prices all 25 outputs. No optimal norm is asserted. The sixteen-setting mixed menu improved more than 395-fold. Even with the extra bit the established rectangles retain a substantial precision advantage. The earlier uniform bound on all mixtures did not charge bin observations.

## Held support and a first precision failure

Install the universal density on the rational dictionary $\{1,3/2,2,3\}^2$. No marginal, occupied ratio or atom is supplied. The dictionary itself is a disclosed restriction here. Fifteen common slopes are fixed before drawing the hidden integer population with seed 59157. The last mass is implied by total probability one. In label order the counts recovered are
\[
 \begin{pmatrix}8&3&14&0\\0&8&0&0\\4&14&0&5\\0&3&0&14\end{pmatrix}/73 .
\]
There are three occupied diagonal entries. The ratio two is occupied at both $(2,1)$ and $(3,3/2)$. The slope inversion obtains individual entries rather than a sum over a ray.

For $t=1/(2\max(i,kj))$, $c=t/(1-t)$ and $l=\log(1-t)$ the probability contribution is
\[
 c-2(i+kj)(l+c)+4ikj(c+t+2l).
\]
The verifier sums 95 terms of the logarithm and bounds the rest by $t^{96}/(96(1-t))$. It rounds the dictionary matrix to $10^{-22}$ with less than one unit error per entry and verifies the rounded data for the hidden population. The inverse multiplier on all 16 rows is $43,500,426.19$ rounded up to the nearest hundredth. Since twice 15 times this multiplier times $10^{-22}$ is below one, the **true** contrast matrix also has rank 15. The direct reconstruction using the rounded matrix has maximum error at most this multiplier times $(10^{-22}+10^{-d}/2)$ on $d$-place probability observations, since the nonnegative true masses sum to one. With denominator 73 known, ten decimal places guarantee exact integer decoding. Nine work here without that guarantee. At seven and five the actual reconstruction fails. Removing any one slope loses injectivity on arbitrary positive probabilities over this dictionary by dimension, without a claim about the discrete denominator-73 prior. This is a paid setting bound. It assumes no free numerical derivative.


## On the damaged Niven calendar, scheduled omissions can hide a failure for free

[Combined schedules](campaign59_together.md) · [Hidden marks](campaign59_hidden.md) · [New panel](fiftynine/clockjoint.py) · [Physical receipts](../artifacts/campaign59/clockjoint.json) · [Independent field replay](../test_composition59_clockjoint.py)

The reverse transfer retains the LIX exchange and knot clients, horizon $6h-3$ and distance demand $h=1+L+2E\ge2$ under known report erasures and unknown false reports. Preserve the Niven price for point, action or both on the operating clock. On the knot clock switch from the old intact product to the eleven installed taps $(0,0,0,2,4,4,1,0)$. The receiver does **not** know if a mark was removed before the run or which one. A knot report costs all eleven installed taps. A failed input remains out. A physical output error is charged separately. Keep the two unknown translates and strides.

**One optimum for each price needs no message about the missing input.** This holds on the entire [combined frontier](campaign59_together.md#what-changes-when-the-calendars-meet). Retaining every choice of schedule at those prices is stricter. Even at minimum knot count $K_0=\lceil4h/3\rceil$, the point price first admits a schedule requiring three failure messages at $h=4$ and both at $h=7$. At that minimum count the action optimum never needs a failure message.

Here is the obstruction. Compare each pair of failure laws by the [exact five-generator computation](campaign59_weights.md#a-faithful-integer-representation-for-comparisons) on the 7,200 opposing histories after stride normalization. Identify the intact law with zero-weight failures. Every difference pattern either contains an original minimum or is one of eight additional masks. The new masks have zeros at 15 and 30 and at one of
\[
 (1,11),(7,17),(13,23),(19,29),\quad
 (2,22),(4,14),(8,28),(16,26).
\]
The only ordered pairs of failure labels realizing any exception are $(0,4),(4,0),(5,0),(5,4),(5,6)$, and each realizes all eight. Index zero is intact. The verifier retains a witnessing history for every exception. If even one new mask has distance below $h$, the conflicts contain the triangle $0,4,5$. Three message values depending only on the failed installation suffice for the whole graph. Otherwise one suffices.

Write $q=K-h$, $z=h-q$. At most $q$ reports can miss each old demand. The first four old demands are missed respectively on U, even dates prime to three, multiples of six and Q, with a second miss on the two exceptional dates. Each additional pair of lost dates in the display belongs to exactly one of the first two kinds. Thus **every** calendar avoiding 15 and 30 for knot purchases is safe. The combined construction even avoids multiples of five, proving the first claim. Conversely the intact law is a lower bound. On $h=3k$ and $K=4k$, every feasible calendar avoids the exceptional dates by saturation. The [latest two messages](campaign59_together.md#the-latest-two-messages) about the operation client are therefore still necessary and sufficient on that family.

For action at $K_0$ let $y=2z-h\ge0$. At an optimum the operation needs $h-y$ Q positions, since each further reduction costs $a+b-c>0$. At least $y$ **ordinary** Q purchases are needed by the first three knot demands. Indeed only ordinary Q hits all three, and 30 hits just one. No Q can then be spent at 15, and any 30 would require yet another ordinary Q. Thus this whole family is safe. For both, the $z$ odd knot purchases are compulsory and sharp at the price. With $x=(z-\lfloor h/2\rfloor+1)_+$ even operation purchases needed and no spare odd dates, exactly $2q$ even knot purchases remain. Both even kinds must therefore be full at $q$ each, ruling out 15 by the second demand. Dates through $h=5$ do not reach 30, and $h=6$ is saturated. For point, $h=2$ does not reach either exceptional position and $h=3$ is saturated.

For attainment the point client at four uses knot dates $1,2,6,11,12,15$. Both at seven uses $1,2,3,6,9,11,12,22,30,32$. In the second example date 32 has the same physical phase as 2. In each, a new mask loses $q+1$ observations. The verifier includes the actual remaining Niven reports charged at multiplicity valuations zero, one and seven. This leaves intact the [earlier all-schedule price](campaign59_hidden.md). The limited information needed at the combined optimum comes from choosing its schedule.

## What are the new deep connections between the recurring lines that the past campaigns revealed?

A choice of operating positions can substitute for a fault address, just as a single extra threshold label can substitute for eight settings. The restrictions work in opposite directions. The combined calendar avoids the hidden differences by choice of dates. The inverse needs those differences to separate actual laws. In a next test force one knot purchase at a normally skipped date and predict the price of retaining both admissible client schedules. Conversely prohibit a useful threshold split and determine whether an adaptive sequence of slopes can still fit the eight-setting budget. The unsplit uniform kernel and the two masks with a compulsory exceptional date give falsification controls.

## Research omissions and constraints

### Policy restrictions

None affected these observation and scheduling experiments.

### Interrupted investigations

The first displaced-ball replay attempted to convert a proper numerical interval to a single float. The corrected calculation starts with a proposed integer enclosure from the lower endpoint and checks both bounds on the entire interval. This change affects the reporting routine. The proof uses the checked bounds.

### Mathematical obstacles

The finite mesh proves uniqueness, leaving the stable inverse on unknown sites and the optimal error dependence on minimum spacing open. Smooth two-date perturbations do not establish equivalence for all longer trajectories. The menu search found improvements without proving the best condition number. The physical estimated-call costs are sufficient upper bounds. The shrinking-slope optimum addresses the probability gap alone.

### Technical limitations

The held table uses an announced dictionary and mass denominator for final rounding. The general finite-support proof requires neither, but uses an upper size bound and separation for its preset mesh. No repeated timing was attempted under shared thermal pacing.

### Scope deviations

The original 15/30 and held 21/42 aperture transfers, repeated fault pricing, and first paid hints remain the [separate LIX tests](campaign59_aperture.md). Here the combined-calendar extension fixes one of the minimum known-damage installations and asks which optimal schedules survive **unknown** damage. It leaves the global minimum installed tap count for this narrower service open.
