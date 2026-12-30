# One integration changes what the spiral measures

[Review](../../campaign57_gln.md) · [Plan before replay](covariance_design.md) · [Exact identity](covariance.md) · [Implementation](zeta_bands.py) · [All bands](../../../artifacts/campaign57_pilot/gln_zeta_bands.json) · [Individual labels](resolution.md)

In [Campaign LV](../../campaign55_waves.md) a fixed finite spectrum explained the movement of whole rings much better than the small residuals *inside* the rings. Reuse its first 33 stored positive ordinates, both centre conventions, the three old bands and the arithmetic target after the integration specified in [the plan](covariance_design.md). No phase or amplitude is fitted. The new comparison is
\[
  B(\log x) \quad\text{against}\quad
  Z_L(\log x)=\sum_{\gamma\in L}\frac{2\cos(\gamma\log x)}{1/4+\gamma^2},
  \qquad x=n+\tfrac12.
\]
Use either the first 8 or 32 ordinates, or the corresponding adjacent midpoints **including** the change in denominator. Applying $\partial_t-1/2$ gives the old finite prediction exactly. The arithmetic values come from the prime-power sums for $B$, independently of the stored frequencies.

For each linear read $P$ the score is $1-\|P(B-Z_L)\|^2/\|PB\|^2$. A mean is repeated across its ring. For a within-ring score, subtract the mean separately from both vectors. Each of the two measurements runs through 16,765,056 sites across all three bands. These sites are highly correlated. The scores are deterministic comparisons of energies.

| Centre 1 radii | Old means 32 | New means 32 | Old within 32 | New within 8 | New within 32 | Midpoints within 32 |
|---|---:|---:|---:|---:|---:|---:|
| 32–127 | .960768 | .999259 | .231212 | .658663 | .918283 | −.391440 |
| 128–511 | .822550 | .996753 | .062222 | .573886 | .805761 | −.997003 |
| 512–2047 | .776562 | .996143 | .007502 | .577717 | .772885 | −.324659 |

At centre 2 the within scores with 32 pairs are .918277, .805757 and .772886. There is a large gain at the level of within-ring variation relative to the old **different target**. The inverse test below asks how much of that gain survives returning to the original integer scale.

## Where the gain sits

Use the old three unit probes repeated along the four sides, with $u$ the oriented side coordinate divided by the radius. The odd probe is proportional to $u(1-u^2)$. The even probe uses $1-u^2$ after centring. The last annihilates both constant and affine functions on a side, using $(1-u^2)(u^2-(r^2-1)/(5r^2))$. For the control move the prediction by $\lfloor r/2\rfloor$ perimeter sites, which is **a quarter of a side up to rounding**. This is the actual shift of the LV implementation. The design text called it a half-side shift. We kept the original operation.

| Centre 1 radii | Odd 32 | Shifted odd 32 | Even 32 | Affine-annihilating 32 | Same value on entire ring, all-site score 32 |
|---|---:|---:|---:|---:|---:|
| 32–127 | .964561 | −.134487 | .436440 | .204907 | .971820 |
| 128–511 | .839457 | −.099387 | .161015 | .110698 | .994799 |
| 512–2047 | .783944 | −.089105 | .042457 | .022015 | .995995 |

On the outer band the full 32-pair score is .996110. A radius-only prediction at $2\log(2r)$ gets almost the same all-site score, yet it predicts **zero** within every ring after centring. For ring means, substituting $\log(2r)$ instead gives −1.479048. This is a control on the time coordinate, since the integer labels are approximately $4r^2$.

For a fixed finite list the log interval of a ring shrinks as $1/r$. Taylor expansion explains why the first derivative matters to the odd test and why affine cancellation removes much of that signal. A second derivative of the actual wave meets a measure of jumps. The sharp drop after affine cancellation therefore gives a more useful limit on the spiral interpretation than the high all-site score. There is no inference of a special centre or a new law of prime locations.

## Precision and scope

The replay uses long-double arithmetic for the cumulative sums in the arithmetic expression and checks $B$ at ten distinct half-integer anchors with 160-bit MPFR, including both ends of each boundary ring. Shared endpoints are checked twice. It tests the mean and centred energy decomposition and the spatial coordinates on the boundary rings. Separate [55-digit tests](../../../test_composition57_gln_zeta_bands.py) check the numerically stable second-difference expansion at six integer labels, all four frequency windows, to absolute tolerance $10^{-11}$. The 33 stored numerical ordinates are the exact input record, with the [precision limits of LV](../../campaign55_waves.md). There is no reliance here on the truth of RH to compute a finite score.

The [separate baseline control](resolution.md) explains why the improvement is almost invisible on individual integers. The [signed gain test](gain.md) asks which frequency information survives before that normalization.
