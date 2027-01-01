# Can a shared deletion at 358 be replaced by a linear relation?

[Prediction](campaign64_product_forecast.md) · [Earlier optimization](campaign63_scroll_thick.md) · [Geometry at 359](campaign62_scroll_paired.md) · [Actual evaluations and counts](sixtyfour/scroll_thick.py) · [Receipt](../artifacts/campaign64/scroll_thick.json)

**In the two closest degree-358 windows every single deleted coefficient is forced to vanish**, even if one first allows arbitrary linear combinations of all the boundary columns. The same holds in the successful degree-359 window. This concerns the original [twenty lifts](campaign61_traces_paired.md) with both signs, neither transposed, projection labels $j=0,2,4,6,8$, omitting $k=02201$ on the plus list and $00122$ on the minus list in addresses $3j+11k$. Their integral determinant has absolute value one. Their score for the additional finite intersections is 23.

## A rank with a physical interpretation

Use the cyclic cubic and Laurent matrix $B_0$ with cyclic rows starting with $(16,-8,4,-2,1)$. For a shift $v$ allow
\[
            y^\beta w^h,\qquad |\beta|+h=D,\quad 0\le h\le2,\qquad
                  \beta B_0+v\ge0 .
\]
They give genuine independent terms upstairs of cost $11D+\sum v_i$ by [the monic remainder](campaign61_traces.md#from-a-polynomial-on-the-cubic-to-a-regular-section-upstairs). For each of the ten projected scrolls write $w=u$ for the omitted branch. A polynomial $F_0+wF_1+w^2 F_2$ vanishing on both retained graphs must satisfy
\[
                       F_0-u^2 F_2=F_1-u F_2=0
\]
on the whole projected scroll. Indeed $w^2+uw+u^2$ vanishes on the retained pair and its roots are generically distinct. These polynomial identities continue across the branch and coordinate boundary even though the original pullback was compared on the torus.

Read both slots on the five cuts $y_i=y_{i-2}=0$. Each has length three on each scroll. This gives 300 scalar observations. Only columns with $\beta_i=\beta_{i-2}=0$ at some cut can contribute. A column meeting several cuts has the same unknown coefficient at each occurrence. Also a column with $h=2$ participates in both slots.

| Cost | $D$ | $v$ | Eligible | Distinct on cuts | Rank on cuts | Left | Balance |
|---:|---:|---|---:|---:|---:|---:|---:|
|358|17|$(34,35,34,34,34)$|7891|292|292|7599|−23|
|358|18|$(32,32,32,32,32)$|8895|265|265|8630|−27|
|359|18|$(31,31,34,31,34)$|8930|259|259|8671|14|

Here the balance subtracts the [inherited restriction bound](campaign62_scroll_paired.md#an-extra-condition-in-each-matched-intersection)
\[
      10(H(D)+H(D-1))-35D-803,\qquad H(D)=(3D+2)(D+1)/2,
\]
after all 300 cuts, the matched divisors with their five embedded points, and the finite contacts. Full column rank on the cuts means exactly that the earlier deletion leaves **every** possible vanishing equation in the window. It does not imply equality in this bound for the remaining columns.

## How to reproduce the entries

Work on the unshifted projection of each sign and transport the evaluation, specializing $\xi=79,C=80$ at 331 as in [LXI](campaign61_traces_paired.md#the-remaining-relations-really-are-independent). The phases of the $y_i$ coordinates under $\tau^{3j}$ are $\xi^{6j9^i}$, obtained from seven times the zeroth column of $B_0$. Thus to evaluate on the translated projection, multiply each $y_i$ by the **inverse** phase. The further power $\tau^{11k}$ is scalar on the first five coordinates. In the coordinate $b_0^2 w$ of [the normalized hyperplane](campaign61_scroll_descent_geometry.md#the-degree-51-equation-lives-over-a-smaller-field), the omitted linear form on the reference projection is
\[
               \xi^{11k}
               \frac{C_s^2\theta_s^3}{\mathrm{mark}_s^2}\ell(y),
\]
where $\ell$ is the first row of the inverse eigenbasis, and $s$ denotes the sign. This one global rescaling of $w$ is invertible on the original coefficient columns. It allows a single specialization of both graphs. Ignoring the relative cube phase on one sign would test a different list.

The [degree-two and degree-three reductions](sixtyone/traces.py) give the unit and five multiplication operators of the dehomogenized coordinate algebra of each finite cut, using $\sum y_i$ as chart. The degree-two quotient has dimension three, as does degree three, and multiplication by the chart is invertible between them. The homogeneous cut has length three over both fields by the proper linear-section calculation on a cubic scroll. Thus the same bases and reductions compute the characteristic-zero values after lifting the unit pivots. A full nonzero minor at 331 proves injectivity in characteristic zero. In particular the 292-column result can recover the deleted coordinates from their simultaneous boundary observations. Using only their separate costs lost this converse.

## Moving all five shifts

A second calculation keeps the same deletion and bound and varies $v_i$ independently in the integer interval
\[
   \left\lfloor\frac{N-11D}{5}\right\rfloor+[-8,8],
   \qquad \sum v_i=N-11D .
\]
With $b$ the lower endpoint, put one count at $\max(0,-\beta B_0-b)$ componentwise for each column avoiding all five cuts. Ignore coordinates above 16. The five successive inclusive prefix sums now count precisely the available columns at each shift. The program takes the maximum on the given sum slice. A [second direct count](../test_composition64_scroll.py) checks the selected shifts and slice sizes.

| $N$ | $D$ | Example maximizing shift | Left | Best balance |
|---:|---:|---|---:|---:|
|358|16|$(33,38,38,35,38)$|6566|−81|
|358|17|$(34,34,34,34,35)$|7599|−23|
|358|18|$(32,32,32,32,32)$|8630|−27|
|358|19|$(24,32,29,32,32)$|9681|−71|
|358|20|$(22,32,28,25,31)$|10706|−201|
|359|18|$(31,31,34,31,34)$|8671|14|

Adjusting the shifts helps at $D=19,20$ but gives no positive 358 balance. The predicted extra savings on the closest two cuts fail. The calculation of **actual** ranks is confined to the first table. No exclusion at 358 follows for the whole residual map, for shifts outside this box, for alternate lists or for unrestricted representatives. A sharper next test would compare restrictions after deleting the proved pivots, looking for simultaneous dependencies at the remaining non-coordinate intersections.
