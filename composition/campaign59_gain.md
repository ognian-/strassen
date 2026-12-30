# LIX · When can a newly independent product be used?

[Prediction](fiftynine/prices.md) · [Real deformation](campaign58_turns.md) · [Interval residues](fiftynine/poles.py) · [Coefficients](../artifacts/campaign59/poles.json) · [Actual products](fiftynine/readout.py) · [Replay](../artifacts/campaign59/readout.json) · [Independent check](../test_composition59_gain.py) · [Deadline consequences](campaign59_gainmenus.md)

**A complete list of informed prices can lose a distinction that changes the very first purchase.** This does not happen under the [earlier matroid hypotheses](campaign57_flatmenus.md). A bound on one-product noise amplification changes the dependence of a repair on the other installed helpers. We can predict exactly which term of a real multiplication is responsible.

## A paid receiver

Continue the nine real product sites of [LVIII](campaign58_turns.md#moving-all-nine-sites-at-once) with $\delta=1/4,\ \eta=1+2i$. Keep the two input linear forms normalized as there. Rotating or rescaling the stored answers before charging noise would change the experiment. Require all 18 coordinates of $AB,AJB$. Stored slots use the real products of factors $a u$ and $w/a$, in order $a=1,1+i,1+2i,1-2i$, where each complex factor denotes its real linear form on the corresponding real and imaginary inputs. The phase on $D$ is
\[
             d=1,\quad i,\quad (-3+4i)/5,\quad (-3-4i)/5.
\]
All have phase one on the unwanted $E$. Each pair of phases gives two independent real projections. Any triple is affinely independent.

Install the first two at every site. A distinct helper adds the third. For one reported erasure every vulnerable site in $S$ must be a helper. For two reported erasures also buy the fourth at every such site. Vulnerabilities refer to the sites on which products may disappear. One **surviving** product, at an unknown address anywhere, can additionally have absolute error at most $\sigma$. Each deletion pattern may have its own direct linear decoder. The largest possible maximum-coordinate error is exactly $\sigma$ times its largest absolute coefficient. Perturbing one maximizing slot attains it. This is separate from unique decoding of an arbitrary corrupted reading and from adding absolute errors in every product at once.

We count distinct helpers first, then the $|S|$ repeats in the two-erasure case. The total additional bill has this surcharge even at a prescribed distinct prefix. Each vulnerable site needs four products, since one surviving projection is insufficient. We keep this four-phase bank. If optional fourth purchases elsewhere are allowed after the prefix, one such purchase cannot reduce the optimum total in the comparisons below. Once rank permits a threatened opening, a single extra **distinct** purchase already removes the singularity. Other phase libraries, a precommitted repeated purchase and changing the two basic phases are different questions.

## Reduction to three scalar constraints

At the continued sites $z_i=1/x_i$ define $D_{(a,b),i}=\lambda_i z_i^a\bar z_i^b$ for $0\le a,b\le2$. Stack the desired complex coefficients
\[
                 \Gamma=2D^{-1}[\,I\quad -iI\,].
\]
The two blocks yield real and imaginary parts of the product with the second input conjugated. The factor two compensates the real-product expansion. For each of its 18 columns the real readout weights $c_{it}$ satisfy
\[
         \sum_t d_t c_{it}=\Gamma_i,\qquad
         s_i=\sum_t c_{it},\qquad s=P\ell,\quad P_i=(1,\Re x_i,\Im x_i).
\]
The last equation is precisely cancellation of the unwanted component, by the real kernel formula proved in LVIII. It is the only global coupling left. At a site with two surviving phases whose real and imaginary parts are $(a,b),(c,d)$ the sum is forced to be
\[
                s_i=\frac{(d-b)\Re\Gamma_i+(a-c)\Im\Gamma_i}{ad-bc}.
\]
Three or four surviving phases allow any real sum.

Fewer than three forced sites have a bounded right inverse even at zero. With three the plane is uniquely determined off zero. Four forced sites cannot serve arbitrary outputs because the requested real directions already generate independent demands for these sums. Consequently with no erasures to guard the threatened placement omits a triple of helpers. For nonempty $S$ the threatened placement omits a pair of helpers and loses the complete erasure allowance at one vulnerable site. With split damage among two vulnerable sites in the four-phase model all helpers still have at least three products. At most two sums are forced and there is no pole. Fewer than the full allowed deletions are handled by ignoring more surviving slots if necessary.

With three basic phases the least maximum coefficient to realize $\Gamma_i=0,\ s_i=1$ is $\kappa_3=5/4$. The weights are $(3/4,-1,5/4)$. Adding the fourth allows
\[
       (3/4-6y/5,\ -1+16y/5,\ 5/4-3y,\ y).
\]
The first and fourth entries alone give a lower bound $15/44$, attained at $y=15/44$. Hence $\kappa_4=15/44$. For arbitrary bounded desired $\Gamma_i$ the optimum is $\kappa |s_i|+O(1)$ by adding and subtracting a bounded lift. The counts for surviving rather than original phases enter these factors.

## Computing the actual coefficient of the pole

For a singular triple $T$, differentiate $\det P_T$ at zero, calling the result $d_T$. All nine are nonzero. For $h\notin T$ write $P_T(i\gets h)$ for the matrix with the row for $i$ replaced by $P_h$. Then Cramer's rule gives
\[
        s_h=\frac1{\varepsilon}\sum_{i\in T}
        \frac{\det P_T(i\gets h)(0)}{d_T}\ s_i(0)+O(1).
\]
The required leading cap for $|\varepsilon|$ times the maximum absolute coefficient is the maximum absolute value of these residues multiplied by the applicable $\kappa_h$, over $h$, output coordinates and surviving pairs at the damaged site. Forcing exact real readout gives the matching lower bound. If $T$ was already noncollinear the leading cap is zero.

The [interval calculation](fiftynine/poles.py) bisects the three cubic roots 120 times, differentiates the three real rows using the velocities from LVIII and encloses the 18 complex targets independently at zero. To invert $D$ first transform the angular index by the three-point Fourier matrix. In band $b-a\bmod3=0$ the cardinal polynomials interpolate the nodes $t_j^2$ in degrees $a$. In either other band the powers $a+b$ are $1,2,3$, so remove $t_j$ and interpolate in $t_j$ at degrees $a+b-1$. Divide by $3\lambda_j$ and restore the Fourier phases. This avoids numerical rank decisions. The interval library uses 42 decimal places. For each row and surviving pair a numerical candidate for the maximizing coordinate is checked against upper enclosures on all 18, allowing ties. Saved endpoints use denominator $10^7$. At a constant-angle line the two other sites of one radius are reflected across it. Each replacement area has the same absolute value with **one common sign reversal**, so their maxima agree even as a combination of forced sums. Other purported ties between distinct winning formulas are explicitly excluded.

Here are two-erasure thresholds for three unprotected pairs when all seven remaining sites are vulnerable. Each row has the same unperturbed line and each placement has full rank at a sufficiently small nonzero displacement.

| Unprotected | Site losing both | Minimum leading cap |
|---|---|---:|
| bc | a | 4.789465 |
| ab | c | 5.639474 |
| ac | b | 7.5522 |

The angular opening speed is identical in these three tests. It cannot order their prices. At a fixed cap $C$ large enough for the finite collection of stable controllers, every pole eventually violates $C$ and every stable controller remains affordable. Thus the original Pappus deadlines persist on both sides. With cap $c/|\varepsilon|$ the deadline classes change at the computed constants. These statements compare fixed $c>0$ strictly off the thresholds and sufficiently small nonzero displacement. At equality the bounded terms matter and the two signs may differ.

## Did the literal product predict the paid fault?

The [real-product code](fiftynine/readout.py) forms real outer products on the original six-by-six monomials, enforces each decoder identity and injects error into a maximizing slot. For four surviving phases the coefficients are affine functions $b_i+a_i y$. The exact minimum of their infinity norm is the maximum of $|a_ib_j-a_jb_i|/(|a_i|+|a_j|)$ over pairs. Indeed the four allowable intervals for $y$ have a common point exactly when they intersect pairwise. The slopes here are nonzero.

* All nine undamaged singular bases and all 27 choices of a damaged site on its line with seven vulnerable sites were replayed at $.001,.00001,\pm .000001$, using all six surviving pairs for damaged sites. The largest absolute discrepancies of the scaled gains from the limiting predictions were $.994,.00993,.000993,.000810$ respectively, rounded. The sign of displacement changes the finite answer.
* Set $S=adefi$ and leave $bc$ unbought. Losing the second and fourth products of $a$ forces the worst coefficient at the **third product of $h$**, in the last $AJB$ coordinate. The predicted scaled gain is $5.652630$. The two checks at $\varepsilon=\pm10^{-6}$ give $5.65266,5.65260$. Error $10^{-9}$ in that one product moves the output by about $0.005653$. The [test](../test_composition59_gain.py) independently minimizes in the original monomials on a finite displacement. A first linear program retained redundant equalities and failed numerically. The check now solves on their orthogonal span and validates all 36 equalities afterwards.
* At zero and with the seven other sites vulnerable, all 336 splits of the two erasures on different sites have a constructed maximum coefficient at most 35.344. Buying $b$ as one more helper leaves only $c$ unbought. The 42 concentrated erasure patterns then have a constructed maximum below 23.543. These are upper witnesses, since choosing a free plane to interpolate a zero at an extra point need not minimize the cap.

The numerical replay checks a realization. The limiting orders and strict comparisons use the plane identity and the interval calculation. The next challenge is to optimize the phase library with a fixed storage normalization, and decide the finite one-sided equality cases.
