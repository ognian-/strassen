# The height of an angular ambiguity

[Plan](campaign63_plan.md) · [Predictions](campaign63_waves_predictions.md) · [Context protocol](context/README.md) · [Arithmetic and origins](sixtythree/waves_height.py) · [Exact counts](../artifacts/campaign63/waves_height.json) · [Checks](../test_composition63_waves.py)

## How two square points imitate each other

Keep the side of the [actual square spiral](lvii_pilot/gln/square.md) and its radius $r$. Its points up to rotation are $z=r+it$ with $1-r≤t≤r$. The projective height of this direction is $h=r/\gcd(r,t)$. With $T=(z/\bar z)^4$, all moments of a field against powers of $T$ recover the sum over each coincident fibre by a finite Vandermonde inverse. The argument is over the complex numbers.

**Only incomparable heights can alias**, except for $t=0,r$ of height one. For a positive reduced slope $u/a$ between zero and one the other ray at angular separation $π/4$ has slope $-(a-u)/(a+u)$. The cancellation is $d=\gcd(a-u,a+u)∈\{1,2\}$. Thus the heights $a,(a+u)/d$ are coprime. The larger one is odd and strictly less than twice the smaller. Indeed $d=2$ occurs just when both $a,u$ are odd. Conversely an unordered pair of heights $2≤a<b<2a$, with $b$ odd and $\gcd(a,b)=1$, yields precisely two mirror pairs of slopes,
$$
  \left(\frac{b-a}a,-\frac{2a-b}b\right)
$$
and their negatives. Both occur exactly when $ab\mid r$.

Thus the uncentred loss in dimension on a full side equals one plus twice the count of such height pairs. The four pairs at 180 are $(2,3),(3,5),(4,5),(5,9)$, recovering nine raw aliases. The [old centred loss](lvii_pilot/gln/square.md) is two. On a prime-power radius only the axial pair remains. More generally the physical phase is injective within a side restricted to primitive heights in any divisibility chain excluding one, provided the ambient radius is still known. Omitting the side would identify rotated copies as well.

After phase grouping, a second reading weighted by $h$ solves the two equations with determinant of magnitude $b-a$. There is an **integral** return to the [reversal study](campaign60_instruments_angles.md). For $g=r/(ab)$ the corresponding half-side coordinates are
$$
 x=2ga(b-a),\qquad y=gb(b-a)
$$
and their mirror $(r-y,r-x)$. For any surviving reversal ambiguity the positive shift is $D=|r-x-y|=g|2a^2-b^2|$. The old first position moment on the private left cell reads $-D$ on its unit generator. The new height-weighted sum at just one of the two folded angles reads $±(b-a)$. These readings generate exactly
$$
 \gcd(g,b-a)\,\mathbb Z
$$
on the ambiguity, since $2a^2-b^2≡a^2\pmod{b-a}$. The first radius $r=ab$ therefore admits integer inversion on this line. At $r=15$, width seven, the two magnitudes are seven and two. Scaling both width and radius by two preserves the four-point obstruction but changes these to fourteen and two. This tests the price of an **integral linear** decoder on class sums. We have not assigned an integral price to the preceding complex phase inversion.

## Two frequencies on the same height count

Use integer perimeter distance $j$ measured from a corner of the radius-$n$ square, modulo $4n$ after identifying simultaneous sign. The primitive positions satisfy $\gcd(j,n)=1$. Summing $e^{2πi m j/(4n)}$ gives
$$
   4\,[4\mid m] c_n(m/4),\qquad
   c_n(k)=\sum_{d\mid(n,k)} d\,μ(n/d).
$$
Indeed four copies of the unit set give the first selection rule. Inclusion and exclusion for the unit condition followed by a geometric sum gives the second. Mode zero yields $4φ(n)$ at height $n$, hence $4ζ(s-1)/ζ(s)$ in $\Re s>2$. Positive side frequency $k$ gives, after division by four, $σ_{1-s}(k)/ζ(s)$ in the same half-plane. Its first frequency is $μ(n)$. This is precisely the phase mechanism of the historical [primitive row](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory148-Ramanujan-orbit-kernel.md), now on a square boundary.

For the finite-board experiment let $Φ$ be the formal series with coefficients $φ(n)$. Its logarithmic derivative with positive coefficient convention has
$$
 (φ\log)*φ^{-1}(n)=(n-1)Λ(n)
$$
by the [all-pairs return formula](campaign56_returnlayers.md) and Euler cancellation. Here $*$ denotes Dirichlet convolution and $φ\log$ means $φ(n)\log n$. Use independent prime-log coordinates, divide the series by its unit leading coefficient and subtract contributions on proper divisors in increasing order. The first side frequency can similarly be recovered from $φ=\mathrm{id}*μ$, without viewing any angular data. On the board through 180 the held-out heights $77,121,143,169,180$ have first coefficients $1,0,1,0,0$ and positive return weights only $\log11$ at 121 and $\log13$ at 169. The calculation checks all heights and side frequencies 1, 2 and 7 against the actual boundary polygons, with numerical trigonometric sums as a separate check.

**The physical angle does not have this Euler product.** Write $A(n)$ for one quarter of the sum of $T$ over the same projective shell. Rotation and reflection give
$$
 A(n)=\sum_{1≤t≤n,\ (t,n)=1}
 \left(2\left(\frac{n^4-6n^2t^2+t^4}{(n^2+t^2)^2}\right)^2-1\right).
$$
In particular $A(1)=1$ but
$$
 A(2)=-527/625,\quad A(3)=-15201022/17850625,\quad
 A(6)=25828343356802/25949335214401\ne A(2)A(3).
$$
Even the clock differs from the [Niven control](campaign57_nivenwalk.md). If a rational slope gives rational turns then $z/\bar z$ is a root of unity in $\mathbb Q(i)$, hence one of $±1,±i$. Only the axes and diagonals qualify. Conversely change the height to Euclidean radius and retain $T$. Then the primitive series over Gaussian points modulo sign equals $2 L_{\mathbb Q(i)}(T,s/2)/ζ(s)$ for $\Re s>2$. Every ideal has four generators up to equality, $T$ ignores units and multiplication by positive integers, and removing positive common integer multiples divides out $ζ(s)$. The local character now multiplies on ideals. [Angle and overlap](lvii_pilot/gln/angles.md) supply a separate receiver. Neither identity predicts how a truncated sum over zeros will score on arithmetic fields.

## Moving two coordinates across each boundary

Follow the [one-label price proof](campaign62_waves_prices.md) on the same eleven radii centred at 15,660, changing the observation from origin 1 to 3. This is a geometric test on an arbitrary hidden field. Each of 88 arcs now loses two absolute labels and gains two. The counts are as follows.

| Quantity | Shift by one | Shift by two |
|---|---:|---:|
| Unchanged cells | 2,472 | 2,320 |
| Changed cells | 168 | 320 |
| Old reflection pairs on changed cells | 43,808 | 83,448 |
| Old midpoints there | 80 | 144 |
| Additional linear, either way | 43,640 | 83,128 |
| Additional points forward | 44,081 | 83,938 |
| Additional points back | 44,065 | 83,922 |
| Additional points when raw nonmidpoints were saved | 81 | 146 |
| Joint affine and mask readings | 5,385 | 5,474 |
| Joint endpoints | 5,369 | 5,458 |
| Independent whole-cell reversals legal at both origins | 2,468 | 2,316 |

Of the 320 changes, 288 move the reflection constant by one cell step and 32 by two. All two-step cases have even cell length. A vector odd under both reversals in an overlapping cell must be constant or alternating on the old interior by composing the two reflections. Oddness kills the former, and the slope kills the latter since its alternating sum on even length is nonzero. Thus the common linear rank is $605472-2320-8=603144$ on unchanged cells, using the original eight linked mask corrections. Each rank is 686,272 and the joint rank is 769,400.

For point queries a changed pair must be hit at least once, since its symmetric two-point mass is an old null direction visible in the new cell or across its boundary. Old changed midpoints and the two new outer coordinates are mandatory too. The [joint-kernel argument](campaign62_waves_prices.md#point-purchases-on-the-changed-cells) uses only steps one or two, at most six perturbed positions, and at least 260 zeros per old changed cell. All hypotheses are checked again. In particular at the new noncentral two-step cells the quadratic-progressions argument has **no** exceptional positions. At the central cells the original nonadjacent mask supports and the same off-mask determinant remain. One more purchase is needed per changed slope, giving $83448+144+2+320=83914$ before the masks. Origin one touches unchanged cells, requiring three whole pairs on each left cell to recover two coefficients in the presence of slope. Origin three touches changed cells, where two more completed pairs per side suffice. This adds 24 or 8. Saving actual inputs leaves just the two outer labels and 144 former midpoints.

The seam contributions to the two affine moments have rank $2·89=178$, since a changed cell has one or two boundary labels and a nonsingular two-moment evaluation when there are two. Each angular rank of eight remains additional. For common reversals the endpoint sums on changed cells differ and overlaps are long, forcing both permutations to be identities there. Four pairs on unchanged cells have to be linked at origin one. Thus $2320-4$ independent signs remain. The same construction recovers the old counts when the movement is reduced to one.

## A cut inside one physical Julia observation

[Movement of the multiplication law](campaign62_waves_motion.md) · [Switched observer](sixtythree/waves_cut.py) · [Edges, masks and choice trees](../artifacts/campaign63/waves_cut.json)

Keep the actual two eighteen-block closed paths $U_8,V_8$. Each double lap has 146 physical iterations. As in [LXII](campaign62_waves_motion.md#an-exact-mixed-calendar), a test chooses one state in the lexicographic list of 243 zero-sum trit words. It uses six windows, each alternating the two corresponding octonion observations. In a switched calibration use the incoming product for windows $1,\ldots,j$ and its image by $A$ or $B$ for the remaining windows. The resulting list of complex maps is the period for the Julia decision. The controller finishes with the **changed product**. Repeating the polynomial period for the decision does not apply the physical cut a second time.

There are $243·11=2673$ named tests including the unswitched one at each state. Evaluate all eight product classes separately on both paths. All 70 distinct scalar pairs have an escaping critical phase within their own double lap or a disc certificate. In the joined tests which contain no such escape, a common list of 31 integer entrance radii suffices across **116** required transitions. In each row take the larger certified exit of the two paths and compare it with every available successor including the return. The [LXI phase proof](campaign61_waves_motion.md#certifying-every-critical-phase) then licenses both arbitrary path choices per window and the OR rule for disconnection on these tests. A seam between the two products is a new edge obligation. Individual certificates alone would miss it.

Write a binary disconnection response as a mask, class zero least significant. An isolated list of all tests with fixed type of cut and fixed $j$, **each initialized at the same input**, sees this many classes.

| Observer | No cut | After 1 | After 2 | After 3 | After 4 | After 5 |
|---|---:|---:|---:|---:|---:|---:|
| $A$ | 7 | 6 | 7 | 7 | 7 | 7 |
| $B$ | 7 | 5 | 4 | 3 | 4 | 5 |

Thus a single early $B$ test distinguishes the previously coincident classes 2 and 6 even though using exclusively that type of reading **loses** two more classes overall. For example $B$ after window one on state 30 returns mask 189, separating them. Test 30 at the initial product has mask 126. With $A$ alone they remain identical since both are fixed by the cut. In contrast, the full measurements of the initial tilted multiplication product, or the final one and the known applied permutation, distinguish all eight. Within each product class even the marked multiplication law cannot identify the original transport among four representatives.

### The changed product is carried forward

Charge one per joined test and $t≥0$ per cut. Allow at most one cut and require that it occur **inside** a measurement. Branches may omit it. Recover the initial product class. The adaptive optimum is $3+t$ for $B$ placed after one or two windows, and $4+t$ for a later $B$. The same $4+t$ is sharp if the only permitted cut is a $B$ at a position hidden until the affected window or never reported.

* Test 0 first. On yes, test 38 while applying $B$ at either of the first two seams. On no, test 38 with no cut. In both cases the current set is now $1,3,4,7$. The switched answer agrees on this branch with ordinary test 38 on the new product. Test 121 on yes or 1 on no. The last two answers identify the current product. Keep the first answer to invert the cut correctly. With a late or hidden seam instead insert one switched test on yes, disregard its answer and continue with ordinary 38. The last reply has the same interpretation irrespective of seam position.
* Follow 2 and 6 until the required $B$. Any preceding ordinary test keeps at least four on their branch, any two keep at least three. A new measurement cannot cost less than three in total on a branch using the cut, by binary capacity. For a late seam the first switched measurement by itself leaves at least six on one branch. If it is second, the only ordinary first test that might suffice with one more is 0, mask 101. The later $B$ masks cannot split its yes pool $0,2,5,6$ evenly. As a third test it still has to split at least three. This proves the claimed lower bounds with the test and cut charges on the **same path**.
* With chosen seam, fixed order costs $4+t$. Ask 0,30,121 then 30 with $B$ after one window. Three fixed binary tests would have to be balanced on all eight. The only balanced nonconstant mask is ordinary 101, precluding even one internal cut at fixed depth three. In the [earlier external intervention](campaign62_waves_motion.md#the-exact-cost-of-recovering-the-original-class) a balanced second test was possible by buying several cuts *between* measurements.

Fixed lists with an unknown $B$ seam cost exactly **$5+t$**, even when the seam is reported just after the cut. For a witness use 30, then 0 with the cut, then 121,0,30 on the changed product. Its four ordinary answers suffice on their own once the change has occurred. To exclude shorter lists, remove constant ordinary readings and repeated masks within each fixed product. Enumerate subsets of the six ordinary masks before the cut and their permutations after it. The 243 possible switched tests give fifteen distinct five-tuples of masks across seam positions. For each pair still tied on the ordinary answers the switched test must separate it at **each** seam. With permanent concealment its two sets of possible answers must even be disjoint. The archive checks both conditions. No list passes at three or four. Thus late disclosure of the cut time is worth zero here, while choosing it in advance saves one observation. The recorded adaptive timelines use known seam positions. Under a permanently hidden seam, apply the late policy throughout.

The reverse test deliberately changes the timing of the payment. The [knot gate](campaign63_movement_knot.md#the-exposed-fourteenth-answer-matters) acts only on evidence that has already arrived. Here a cut can be chosen from a single early response, yet the response **containing** that cut is usable as the next ordinary observation only for the two early seams. The result is a statement about a particular complex polynomial receiver of transported octonion data. It supplies neither an octonionic Julia criterion nor a conclusion about arbitrary motion.

## Resolving the two archived angular bills by height

[Same arithmetic fields and ordinates](sixtythree/waves_exchange.py) · [Masked components and movement certificates](../artifacts/campaign63/waves_exchange.json) · [Frozen scores](campaign62_waves.md)

Start with the exact archived masks and fit on the central rings $r=14940,15660$, keeping both label origins. Positions touched by either projected mask on one side have $r+t≡0\bmod 30$. Since $30\mid r$, every one has $\gcd(t,r)≥30$. **Every contribution is imprimitive**, even after the within-cell linear fit and odd projection. Splitting the original field by primitive status, extending by zeros and applying the same linear observer gives exactly zero on the primitive part. Recomputing a different fit on the primitive sites would change the question.

The raw two-row supports occupy heights $\{2,3\}$ and $\{1,2,3\}$ at both radii. The projected rows touch all divisors of $r/30$, eight and twelve heights respectively. Thus the directly sampled angular alias of heights two and three is being billed against a larger arithmetic field. To see the effect, write $P$ for the two projected rows on a side, $G=PP^t$ and $u_h=P X_h$ for each zero-extended height slice of an input. In the following comparisons “apart” is $\sum_h u_h^t G^{-1}u_h$ and “joint” uses the **sum** of the vectors before taking the squared norm. Sum the four sides. The checker reconstructs each archived target and scaled reading as that vector sum before running the new movement.

| Radius | Input at origin 1 | Apart | Joint |
|---:|---|---:|---:|
| 14,940 | Prime jumps | 325.2820 | 267.1967 |
| 14,940 | Scaled jump forecast | $2.0011·10^{-6}$ | $5.6944·10^{-14}$ |
| 14,940 | Cumulative field | .7739920 | .0000876243 |
| 15,660 | Prime jumps | 892.6046 | 578.9032 |
| 15,660 | Scaled jump forecast | $1.7512·10^{-7}$ | $4.9114·10^{-13}$ |
| 15,660 | Cumulative field | .5153395 | .0000642663 |

At origin 2 even labels occupy these slots, so both prime rows are identically zero. The two joint cumulative values remain .0000876243 and .0000642663 at the shown precision. This is a particularly strong failure of adding separate height energies. The Dirichlet inverse above applies to primitive side counts. Even knowing all these separate quadratic bills would discard the signs responsible for cancellation.

## One transposition per arc, chosen once for both origins

Use the eleven rings at the third band. Keep the two endpoint-matched controls, every fitted residue-line coefficient rule, the angular correction and the original exponents. The intervention exchanges two **jump values before refitting**, one pair in each arc, with the same absolute pair at both origins. The two positions must share a residue modulo 30 and belong to that arc at both origins. This ensures a common permutation on the whole union. The discarded and incoming boundary labels are untouched. The spectra and controls are held fixed.

For each origin $c$ let $M_c$ denote its orthogonal signed projection, extended by zero beyond its own domain. For a fixed difference of forecasts $F_c$ (scaled minus rival), form $Z=M_1 F_1+M_2 F_2$ in absolute coordinates. Since $M_c$ is self-adjoint and idempotent, swapping $Y_i,Y_j$ changes the combined cross term by
$$
                  (Y_i-Y_j)(Z_j-Z_i).
$$
A prime-composite pair in the same residue has first factor $\log i$ when $i$ is prime. For each prime it suffices to try the extreme composite $Z$ values of its cell. Composite-composite pairs contribute zero. A prime-prime pair is bounded by the range of the log labels times the range of the prime $Z$ values within that residue. At every arc the prime-composite extrema strictly beat this bound in both directions. The independent-origin control optimizes the two summands separately over exactly the same common cells.

Report the signed **numerator** contrasts, divided by the original joint projected jump energy $23320930.6264074$, in units of $10^{-11}$. The denominator remains fixed across interventions. A changed target's own projected energy would give the same sign but potentially different extrema. Each column gets its own minimizer and maximizer.

| Test | Over zero | Over translated | Over successor |
|---|---:|---:|---:|
| Archived joint | 5.36057 | −.0392312 | 8.92844 |
| Common minimum | −19.97045 | −5.15786 | −30.38252 |
| Common maximum | 30.67304 | 5.08003 | 48.29419 |
| Independent minimum | −19.98506 | −5.15953 | −30.40896 |
| Independent maximum | 30.69121 | 5.08293 | 48.31776 |

The single maximizing translated witness reverses both original losses simultaneously, to about **+5.11576 and +5.04430** at the separate origins on the same scales. The independent optimum overstates the achievable gain. The [archive](../artifacts/campaign63/waves_exchange.json) records every common pair. These are deterministic sensitivities in the original floating evaluation, without retuning. They supply no statistical evidence in favour of any wave.

Conversely, no nonidentity exchange of this form preserves even one whole signed output space. The difference between a vector and its permutation has at most two nonzero coordinates per cell. Oddness requires those to be opposite points of a reflection pair, and orthogonality to the slope then kills the difference. Thus preservation would require **every** vector in the space to have equal entries at each exchanged pair. Yet the difference of the two coordinate impulses has nonzero odd projection. It cannot be a dense slope, and the [coupled masks](campaign62_waves_prices.md) would require a contribution on the other cell as well. This also handles a swap involving a midpoint. Physical perturbation before refitting and symmetry of the retained answers are different operations.

## Scope of the transfer

The exact arithmetic support predicted where the angular projection can see an input. The integrated receiver returned a separate problem for arithmetic observations, to retain cross terms across heights instead of only shellwise magnitudes. The switched Julia case gives a second test of the same operational issue. A measurement invisible on its own can become useful after a particular seam. The converse fails for arbitrary relocation of the seam. The old scores, failed bands, signed-mask ranks and earlier remedies for slow escape stand. No arbitrary cut inside a single lap, independently chosen zero at each height, or new zeta band was tested here.
