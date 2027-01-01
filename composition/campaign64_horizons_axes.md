# LXIV · An eighth switch is forced at all five remaining gaps

[Predictions](campaign64_horizons_predictions.md) · [Earlier three-switch shortfall](campaign63_horizons_axes.md) · [Independent incidence check](sixtyfour/horizons_checks.py) · [Archive](../artifacts/campaign64/horizons_checks.json)

**None of $461,463,467,491,499$ can be marked at eleven cycles, even by a less packed minor.** This closes the missing implication in the [previous signed comparison](campaign63_horizons_axes.md#returning-to-the-two-finite-budgets). Together with the earlier programs this gives equality of the supplied-axis and signed-program lists through the entire eleven-cycle budget. As before, only anonymous additive feasibility is observed, on supplied axes. There is no addressed measurement. All arithmetic tests concern these explicit incidence diagrams.

## Keeping the original sign and nonzero requirements

Use the [connected matching reduction](campaign61_horizons_sections.md#from-large-sums-to-an-affine-family). A failed comparison at one of the proposed primes would require divisibility of a **nonzero** connected signed minor after pruning unused edges. Smaller budgets already exclude them by the [complete upper-quarter list](campaign61_horizons_sections.md#the-upper-quarter-threshold) at ten. The simultaneous nonzero reduction applies since $p-1>3b-2$. Keep arbitrary entry signs and determinant signs. The earlier theorem excludes any such minor at $b=11$ with eight disjoint alternating switches at one matching. We show that fewer than eight cannot work either. The previous ten-cycle separation of 277 from 281 stays unchanged.

In the dual binary cycle space let $t$ be maximal for forbidden squares in direct sum. There are $3^t$ seed choices, each a product of three-corner squares. The $d=11-2t$ remaining coordinates carry affine fibres. Each further restriction either deletes seeds or imposes one exterior equation with activity controlled by an affine seed bit. On any affine family of matchings the varying edges form disjoint alternating cycles and the combined sign is a character. Therefore the signed contribution of a fibre is zero or its signed size. More importantly **any affine family of dimension eight**, without any sign hypothesis, already gives the eight switches. In particular two unrestricted fibres in exterior dimension seven or an entire two-by-two-by-two box in exterior dimension five suffice.

There is at least one forbidden plane. With just one the [old intersecting-plane argument](campaign57_gap.md#one-shared-bit) gives odd part at most eight or a signed pair of powers through exponent ten. None of the proposed primes divides $2^j\pm1$ for $1\le j\le10$. With two squares there is at most one unrestricted fibre, so the absolute sum is at most $128+8\cdot64$. At three or more squares the absolute bound $3^t2^d$ is at most 864. Each upper bound is less than $2p$. Thus if $t\ge2$ the oriented determinant must be exactly $p$ and a singleton fibre must occur.

Select $d$ independent exterior equations active at this singleton. A seed on $k$ of their inactive hyperplanes contributes at most $2^k$ in magnitude. Each inactive hyperplane contains at most two thirds of the seeds. At $t=4,5$ the chord from $k=0$ to $k=d$ gives
\[
                 3^{t-1}(2^{d+1}+1)\ \le\ 459 .
\]
This is just short of the first of the five gaps.

## Two squares

Take $d=7$. Every inactive hyperplane has at most six seeds and two distinct ones share at most four, as checked on the actual punctured squares.

* Without any contribution of magnitude 128 at least seven must have magnitude 64. Six, two quarters and a singleton give at most 449. Those seven require $7\cdot6$ inactive incidences, using the whole capacity of seven hyperplanes. Two distinct six-sets could not fit in the seven, while seven identical ones would miss one of the seven every time.
* With one 128 there are at least four 64s by the same 449 bound. On the five indicated seeds at most four inactive incidences are missing. Thus at least three selected hyperplanes contain the entire five and must be the same $H$. Outside $H$ a contribution is at most 16 and one is a singleton. For $|H|=5$ this gives at most $128+4\cdot64+3\cdot16+1=433$. At six, unless the sixth also gives 64, the upper bound is $128+4\cdot64+32+2\cdot16+1=449$. With all five halves present a different hyperplane would lose at least two of these six incidences, so at least five of the seven equal $H$. The exterior contributions are now at most $4+4+1$, giving **457**.

## Three squares

Take $d=5$. The 126 affine hyperplanes contain at most 18 seeds. Those below 18 have at most 15. Two distinct ones share at most 12. The small incidence check also counts complete binary boxes and the minimum number of points lost by any subsequent hyperplane that cuts their intersection.

If the five selected hyperplanes have multiplicities at most three, maximize the sum of the $2^k$ by convexity over multiplicities with fixed total five and cap three. Every extreme point has multiplicities three and two. Thus an upper bound is $12\cdot32+6\cdot8+6\cdot4+3=459$. With multiplicities four and one an upper bound on a pair $H,J$ is
\[
   32|H\cap J|+16|H\setminus J|+2|J\setminus H|+27-|H\cup J| .
\]
Reaching 461 requires $|H|=18$. At $|H|=15$ or less the bound is at most $12\cdot32+3\cdot16+6\cdot2+6=450$. The remaining possibilities are as follows.

| $\lvert J\rvert$ | $\lvert H\cap J\rvert$ | Upper sum | Complete boxes in intersection |
|---:|---:|---:|---:|
|14|10|461|1|
|15|10|462|1|
|15|12|492|3|
|18|12|495|3|

At ten every intersection fibre must remain unrestricted. At twelve any further exterior restriction active somewhere there would cut at least four of the twelve, losing at least 64. Deleting any two seeds there also loses 64. Even one deletion leaves a complete two-by-two-by-two box. The incidence check for the table encodes each square by $00,01,10$, runs over all nonzero six-bit normals and both constants, and intersects with all $3^3$ binary boxes. Thus in every remaining case there are eight switches.

Finally let all five selected hyperplanes coincide. At sizes below 14 the total is at most $13\cdot32+14=430$. At 14 the bound is 461, forcing the entire hyperplane of fibres to be unrestricted. It contains a complete binary box, by choosing the two majority values in every square. At 15 the bound is 492. One seed-only deletion loses 32. A different inactive hyperplane misses at least three of the fifteen and loses at least 48. Thus all fifteen fibres are unrestricted and again contain a full box.

At size 18, if no further exterior restriction is active there, the signed answer is a multiple of 32 plus a displacement of at most nine. All five proposed primes are farther away. A distinct new restriction gives an intersection of size at most 12. Size at most ten gives at most $10\cdot32+8\cdot16+9=457$, eleven never occurs and twelve contains three boxes. Reducing one more fibre costs at least sixteen from the bound 489. A seed-only deletion or a further hyperplane cutting at least four would leave below 461. Thus a full box again survives.

These tests allow all same-fibre cancellations. They use occupation constraints in reverse to force the geometry needed by the previous eight-switch proof. Mere enumeration of signed programs had no way to exclude smaller switch collections. Conversely the earlier contraction and sign computation are essential once this incidence bound finds the eight switches.
