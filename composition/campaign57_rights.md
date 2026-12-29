# How many pasts matter on the all-odd ray?

[Design](fiftyseven/radial.md) · [LVI interval criterion](campaign56_radialjoins.md) · [Public readings](campaign56_publicray.md) · [Allowance](fiftyseven/enlarged.py) · [Physical witness and sharp contacts](../artifacts/campaign57/enlarged.json) · [Finite horizons](fiftyseven/rights.py) · [Interval implementation](fiftyseven/_rights.cpp) · [Counts](../artifacts/campaign57/rights.json) · [Backward checks](../test_composition57_radial.py)

The 37 hidden requirements have a sharp failure at an error of **$3497/6817$ of a radius** with the public phase protected. If the first phase can also be approximated, the obstruction is almost entirely a rounding tie at that first date. Exact continuation memory on the original contract grows **linearly in bits** with a past and future of comparable duration.

## Clipping a common hidden trajectory

At dates $j$ separated by two all-odd shortcuts or four ordinary ticks set $x_j=2r_j-\sqrt{n_j+1}$. On this ray $n_{j+1}+1=9(n_j+1)/4$. Use the actual nearest radius modulo four at the public date and keep the first other public phases zero on both clocks. At the sampled dates a tolerance $K/2$ allows an integer report $r_j$ within that distance of $\sqrt{n_j+1}/2$. At $K=1$ the two physical centres give exactly the same nearest reports, by the two extra odd shortcuts. For larger errors state which radius is being approximated. On an undisclosed date an ordinary nearest choice is always available.

Writing $h_j=r_j\bmod4$, the exact transition is
\[
  x_{j+1}=3x_j/2+d_j,\qquad
  d_j\equiv 2h_{j+1}-3h_j\pmod4,\qquad |d_j|\le5K/2.
\]
Propagate unions of intervals with that affine map, clipping at $[-K,K]$ and initially $[-1,1]$. Repeat with strict endpoints. For a fixed digit string the constraints on $x_0$ are intervals with slopes $\pm(2/3)^j$ in $K$, or constant at the protected public date. At first contact two ends coincide. After clearing powers their meeting value has denominator at most $3^{48}+2^{48}$, since between dates $i,j$ the intercept has denominator dividing $2^{j-i}$. This also covers contact with the protected date. Bisection and rational reconstruction choose a candidate. The two exact propagations at that rational prove the threshold directly.

| Public sample at zero | First closed $K$ | Dates of contact on an attaining path |
|---|---:|---|
|Exact nearest|$6994/6817$|38 and 46|
|Same relaxation as the hidden ones|$79766443492976166317458/79766443358347486574017$|0 and 48|

With the public sample fixed the critical eight transitions are $(-1,-1,1,-1,-1,2,-1,-1)$, sending $K$ to $-K$. They give the denominator $3^8+2^8$. Both strict calculations die on inserting the last reading. At either critical bound every closed solution must touch a relaxed end. For the protected first date alone, one can also see this from the final singleton and the positively sloped transitions. An equality to the nonintegral rational $K$ is impossible for $2r-\sqrt{n+1}$ with $n$ integral. Thus the closed value is an infimum for literal starts.

Above the infimum, pick an interior path. The congruences fix $r_0$ in a progression modulo $2^{50}$ by the backward lift of LVI. At large radii in that progression, rounding $(2r_0-x_0)^2$ to the next multiple of $4^{49}$ perturbs the initial error by a quantity tending to zero. The public phases on the other dates are given by the independent irrational multiples $\sqrt3,\sqrt{3/2},3/\sqrt2$ of the starting real radius, up to errors tending to zero. Together with 1 these are rationally independent, so each prescribed interior joint phase is attained in the progression. The supplied start uses $K=2203241989/2147483648$ and works also for the separate real radii $\sqrt{n+1-c}/2$, $c=1,2$. Every inequality is checked after squaring. The exact infimum above refers to the moving coordinate with $n+1$. The panel independently replays all 37 earlier single deletions. The all-ones guard is exactly 1, so changing 70 to 94 or even to 1 leaves the conclusion intact. This is a finite-observation statement.

## An exponential count from one exposed endpoint

Let $R(n,f)$ denote the number of different sets of legal $f$-letter continuations among legal fully specified histories of $n$ readings. The alphabet consists of all four residues. Take $K=1$ throughout. For $n\ge2$,
\[
 \frac{2^{n-2}}{1+2^{n-1}(2/3)^f}
 \ \le\ R(n,f)\ \le\ 4(1+4(2^n-2)).
\]
In particular $\log_2 R(n,f)=n+O(1)$ as soon as $f\ge n\log_{3/2}2$. For any fixed positive ratio $f/n$ the bounds imply $\Theta(n)$ bits. A report arrives every two or four ticks. The comparison uses the same named observations on the two clocks.

**Upper bound.** The current state consists of the last residue and the possible open intervals for $x$. There are at most two intervals. If two, they lie respectively in the two outer halves. Indeed a step with $d=0$ expands and clips, a step with $d=1$ or $-1$ keeps just one sign of the previous cell, and a step with $d=\pm2$ sends the two extreme pieces to opposite outer halves. These are all the congruence classes. Every surviving interior endpoint is a propagated clip $\pm1$ of age $k\le n-1$. Its reduced denominator is $2^k$, so there are $2^k$ possible positions of that age.

An endpoint, its original sign and the last residue determine the entire suffix of that age. With $x$ its current value and $e=\pm1$ the old clip,
\[
             2^k x=2^{k+1}r_{\rm last}+3^k(e-2r_{\rm old}).
\]
This determines $r_{\rm last}$ modulo $3^k$ and hence modulo $4·3^k$ given the terminal letter. At each intermediate date the real doubled radius is determined modulo eight, giving the nearest letter uniquely because the intermediate denominator is a positive power of two in lowest terms, different from 1. The old radius follows from the sign. Now choose a **deepest** endpoint of a state. Starting with the entire old clip and following this suffix gives at most two components. Earlier constraints can only discard components, since a new boundary strictly inside one would be older than the chosen deepest endpoint. The component touching the chosen endpoint must stay, leaving at most two choices. Including the whole clip and summing over ages and signs proves the bound. Here the image of the original endpoint really is a boundary of its suffix cell. Each fixed step is injective on its domain and the two images when $d=\pm2$ are disjoint.

**Lower bound.** Fix last residue 1. For each of the $2^{n-2}$ positive odd numerators over $2^{n-1}$, realize that point as a **left** endpoint by taking the old clip $e=-1$ in the equation above. The congruence determines an integral last radius in the specified residue, and the old radius is integral by parity. Round at all intervening dates and approach the old clip from inside. The choices have positive width, so the finite lift applies. If a second component exists it lies on the negative side. Now require an all-odd future. From residue 1 that requires $x>0$. Thereafter an odd letter determines the sign of the next departure by the rule of LVI. Each future word has an interval of width at most $2(2/3)^f$ on the positive half. In detail the signs on the $f$ departures are determined by the starting letter and the next $f-1$ letters, while the terminal odd letter is free. The first open sign cylinder meeting the positive state interval in the natural order of the line therefore locates its left end to that accuracy. At most $1+2^{n-1}(2/3)^f$ of the constructed ends can share it. This proves the claimed lower bound using just a subset of continuations.

## Finite memory at a fixed deadline

Use dyadic endpoints for $4x$ on the past, then round outward to a grid of denominator $3^f$ for the future. This last operation is exact for the decision. All boundaries pulled back from future clips on $4x$ are on that grid, including when $K=5/4$. Equivalently a transition to the next coarser grid divides the old numerator by two, then adds $4d3^{f-1}$ and clips. Taking a floor on the left or a ceiling on the right commutes with this division and the corresponding rounding. Gaps consisting of single points have no effect on open tests. Intern the four child names, with zero denoting rejection. Each accepted history has an extension by a nearest reading, so requiring all earlier stopping times makes exactly the same distinctions. For $K=5/4$ this census permits the same error at **every** date, including the first. The proof of the two-component bound was for $K=1$.

| Radius tolerance | Past | Legal prefixes | Interval records | Largest number of components | Rights after 2 | After 4 | After 6 | After 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|1/2|10|223,504|8,272|2|15|669|5,098|8,210|
|1/2|14|18,447,900|131,344|2|15|894|18,502|72,589|
|5/8|10|1,017,700|44,772|4|14|5,825|32,846|43,372|
|5/8|13|58,846,088|321,860|4|14|13,618|130,772|246,643|

At past length ten the enlarged tolerance buys one fewer right at horizon two, then needs over eight times as many at horizon four. More tolerated readings do not give a monotone rule for state merging.
