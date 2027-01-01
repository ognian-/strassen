# Losing two graphs in a restriction test

[Prediction](campaign65_product_forecast.md) · [Window and chart](campaign64_scroll_thick.md) · [Matrices](sixtyfive/scroll_pivots.py) · [Ranks](../artifacts/campaign65/scroll_pivots.json) · [Independent counts](../test_composition65_scroll.py)

The **degree-358** constant shift retains every boundary pivot after losing **any two** individual graphs. The **degree-359** shift, with fewer coefficients to recover, loses **exactly two** pivots after **every** pair of losses. Extra global dimension does not predict this order. Keeping the separate cut addresses explains it. These are ranks on the boundary of the actual scrolls. They do not measure the index of the surviving lattice or the minimum degree of a section.

## A residual restriction which can be computed completely

Use the original two signs, both untransposed, $j=0,2,4,6,8$, omitting $k=02201$ and $00122$ respectively at addresses $3j+11k$. Keep the [normalization of LXIV](campaign64_scroll_thick.md#how-to-reproduce-the-entries) and write a term as $y^\beta w^h$ of degree $D$ with $h\le 2$. At each of the ten projections the omitted graph is $w=u$. Write
\[
        a=F_0-u^2 F_2,\qquad b=F_1-u F_2.
\]
Use the two polynomials $a,b$ on the five cuts $y_i=y_{i-2}=0$ per projection. They must both vanish for a polynomial $F_0+wF_1+w^2 F_2$ through the retained graphs. As before each cut has length three on the smooth projected surface. All terms with
\[
                    r(\beta)=\min_i(\beta_i+\beta_{i-2})=0
\]
are forced to have coefficient zero by the simultaneous rank on these 300 values.

Keep the remaining terms, and restrict to the **first infinitesimal neighborhoods** of these same cuts. The first additional readings have dimension $2\cdot300=600$. Indeed the conormal module on each cut has basis $y_i,y_{i-2}$ in the given chart, since the two functions cut out a finite scheme on a smooth surface and form a regular sequence there. This also applies if the cut is nonreduced. For the residual terms the functions $a,b$ are already in the cut ideal. Only terms with $\beta_i+\beta_{i-2}=1$ contribute. Delete the unique factor on the two axes and read the remaining monomial on the original length-three algebra, including its **full** phase from before deletion in the pulled-back frame. There is no derivative of $u$ since the residual monomial itself vanishes. The two axes give two independent conormal slots.

| Price | $D$ | Shift | $r=0$ columns on each cut | $r=1$ columns | First additional rank |
|---:|---:|---|---|---:|---:|
|358|17|$(34,35,34,34,34)$|58,59,58,59,58|826|600|
|358|18|$(32,32,32,32,32)$|53,53,53,53,53|750|600|
|359|18|$(31,31,34,31,34)$|51,50,55,48,55|751|600|

All three residual maps are surjective on these first neighborhoods after fixing the values to zero. This disproves the predicted saving here. The matrices use the actual monomial eligibility test $\beta B_0+v\ge0$ and the same specialization at 331 as LXIV. A full row minor lifts. Thus eliminating the 600 additional conditions removes exactly 600 from the domain and 600 from the space of compatible restrictions. The previous guaranteed balances $-23,-27,+14$ remain unchanged. A zero first jet need not kill the 226, 150 or 151 remaining linear combinations of the $r=1$ terms. Deleting these terms wholesale would give up available columns.

## The exact price of two missing graphs

In this experiment change the boundary observations before imposing the original forced zeros. Every $r=0$ column meets exactly one of the five cut types for these windows. The third column of data in the following table counts the nullity of the **original $r=0$ coefficient map** after erasing readings. The other coefficients are zero on these cuts regardless.

| Window | Any one of 20 losses | Any two of 20 losses | Sharp number tolerated |
|---|---:|---:|---:|
|358, $D=17$|at least 7|at least 22|0|
|358, $D=18$|0|0|2|
|359, $D=18$|0|2|1|

Each retained graph supplies three scalar observations per cut type. After two losses only 54 are available on each. The two size-55 groups at 359 force two lost coordinates in total. The single-loss obstruction in the $D=17$ window already follows from $292>285$, and $265>255$ excludes three losses in the constant-shift window. The rank check below proves the complementary bounds.

Write $M$ for the original 300-row value matrix. A single graph at a projection gives $a+s u b$, where $s=\xi^{11e}$ for $e=1$ or $2$ according to the **retained** graph. Thus the new null directions in value space are $(-s u x,x)$ with $x$ arbitrary in the length-three algebra at each of its five cuts. If both graphs at that projection are lost, the whole 30-dimensional value block is free. The two indicated spaces span it because multiplication by $u$ is invertible on these cuts. One can verify this without any extra rank assumption. The constant-shift test gives rank 30 even on these paired spaces in the specialized matrix, so they span, and the same $u$ occurs for every shift. Consequently no division by a branch value on an unchecked cut is required.

Take a left annihilator $T$ of $M$ by elimination with an appended identity. On any one or two of the twenty spaces just described, the nullity of $T$ is the dimension common to the lost space and the image of $M$. Since $M$ is injective this is precisely the ambiguity of the coefficients. The program checks all 20 singles and 190 pairs in each $D=18$ window. Lower ranks at 331 would alone be inconclusive. Here the upper bounds on nullity from those minors agree with the lower bounds from the individual group sizes. This proves equality in characteristic zero.

The [mixed omission test](campaign65_horizons_bank.md#an-individual-missing-coordinate-is-fatal) gives a reverse prediction. Releasing a coefficient independently from each reading can break a real incompatibility. Here even a single lost graph leaves a prescribed line of allowed pairs, of slope $-s u$. Releasing both slots independently would count 30 free coordinates and predict the two-loss failure at 359 already after one loss. The actual line test rules that out. In the other direction the cut groups show where a second local constraint is forced despite spare total capacity. Analogously the mixed test must use the shared coefficient at its own row, before aggregation over the whole Fourier array.

The previously proved [integral common section at 359](campaign61_traces_paired.md) remains the geometric control. These ranks do not decide existence at 358. Next restrict the remaining conormal combinations and the terms with $r\ge2$ to the non-coordinate contacts, keeping their coupling to the cut data. The five cut types alone stop short of the full residual map.

## A decision with the shift hidden

Hide which of the two $D=18$ windows was installed. Name any pair of missing graphs and ask whether all the original boundary coefficients remain determined. Supply only the pair of addresses and the common list of graphs, with neither a coefficient array nor its width. Exactly one binary message is necessary and sufficient by the decision date. The same pair gives opposite answers, and sending the shift choice works uniformly over the 190 pairs. With a single loss the answer is always yes and no message is needed. With three losses both windows fail by total dimension. This assertion prices the stated decision. It does not reconstruct the coefficients or disclose an unknown lost address.
