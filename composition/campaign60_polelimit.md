# LX · Which helper pays for the second error?

[Forecast](sixty/polelimit.md) · [Study protocol](context/README.md) · [Joint experiment 3](campaign60_plan.md#six-joint-experiments) · [LVIII chart](campaign58_turns.md) · [LIX gain](campaign59_gain.md) · [LIX menus](campaign59_gainmenus.md) · [Double angle](campaign60_polelimit_tie.md) · [Phase design](campaign60_polelimit_phase.md) · [Late cap](campaign60_polelimit_cap.md)

**One more noisy product moves some distinctions from the first to the second purchase.** On the original bank and two erasures, 46 cuts of the new gain calendar are invisible to every question through purchase one, then visible at purchase two. This includes two caps giving the same informed prices after every possible first purchase and different optimal prices once $e,h$ are both purchased. The analysis below also resolves the old open equality cases on a uniform interval.

A second question asks how much of this sensitivity is forced by the geometric configuration. Optimizing the phase bank for the worst legal omission lowers the one-error leading constant from $413.381172$ to $108.195110$ with common phases and to $80.301088$ with site-dependent phases. The [phase proof](campaign60_polelimit_phase.md) identifies two exceptional triples that impose opposing requirements. The [cap experiment](campaign60_polelimit_cap.md) keeps the old phases and makes the sender commit to real helpers before seeing the cap.

## The physical question

Use the nine sites and continuation of [LVIII](campaign58_turns.md#moving-all-nine-sites-at-once) with $\delta=1/4,\eta=1+2i$. Keep every coordinate of $AB,AJB$ and the original normalization. The old phases, in slot order starting at zero, are $1,i,(-3+4i)/5,(-3-4i)/5$. Two products per site are always installed. A helper means buying the third. For one erasure install helpers at all vulnerable sites $S$. For two, buy both extra phases there. Keep the surcharge $|S|$ for two erasures. The damage positions are disclosed before choosing each direct linear decoder. The error positions on the surviving products are unknown.

Allow absolute error at most $\sigma$ in either one or two distinct products. For each output column of the decoder, a single error costs its largest absolute coefficient. Two errors cost the sum of its two largest magnitudes, or the largest such sum within one site when both errors must be there. Multiply by $\sigma$ and maximize over output columns. The adversary can choose signs to attain the price. It cannot count the same stored product twice. No arbitrary corruption correction is assumed.

Use $x_i$ as in LVIII, $z_i=1/x_i$, $\lambda_i=z_i^2/\prod_{j\ne i}(z_i-z_j)$, $P_i=(1,\Re x_i,\Im x_i)$ and
\[
 D_{(a,b),i}=\lambda_i z_i^a\bar z_i^b,\quad 0\le a,b\le2,\qquad
 \Gamma=2D^{-1}[I,-iI].
\]
For a given output let $\Gamma_i=X_i+iY_i$. The real coefficients must obey
\[
 \sum_t d_t c_{it}=\Gamma_i,\qquad s_i=\sum_t c_{it},\qquad s=P\ell.
\]
Here is a way to make the last equality exact throughout the interval, without a rank estimate for the unwanted component. Over the complex numbers, its five moment rows are independent by Vandermonde interpolation. The four-dimensional nullspace consists of evaluations of $Q(z)/z^2$ for $\deg Q\le3$, by the vanishing moments through degree seven of $1/\prod_{j\ne i}(z_i-z_j)$. The continuation equation makes this the span of $1,x,\bar x,x^2$. The five functions $1,x,\bar x,x^2,\bar x^2$ are independent on the nine sites. Multiply by $x^2$ and substitute $\bar x=1/x-x^2/4+\varepsilon\eta$. The resulting polynomial of degree at most six vanishes at nine distinct points only when identically zero. Its constant and linear coefficients successively remove $\bar x^2,\bar x$. Intersecting the two conjugate spans gives exactly the three stated real relations.

Two surviving phases force a sum, with normal $(r,s)$ solving dot product one with each of their two planar unit vectors. Three permit any sum. Four forced sites cannot support every output because those forced-sum rows are independent on the real span of all requested columns. Nonzero displacement makes every triple of sites independent here. At zero the exceptional triples are
\[
 abc,\ def,\ ghi,\ aei,\ afh,\ bdi,\ bfg,\ cdh,\ ceg.
\]
With $S$ empty we may omit a triple. Otherwise at most two helpers may be omitted outside $S$, because all erasures can concentrate at one site. A price diverges only on a forced exceptional triple. This requires the undamaged omission of that triple, or a pair on it and a concentrated loss at the remaining site. Split losses leave at most two forced sums. Missing fewer than the allowed number is handled by dropping more surviving products. The finite bounded controls below include these cases.

## Factor the leading obstruction

Write $T$ for a forced exceptional triple in its displayed order and $d=\partial_\varepsilon\det P_T(0)$. For helper $h$ outside it let $A_{hj}$ be the determinant with row $j$ replaced by $P_h$. Then $Z_h=\varepsilon s_h$ has the limit
\[
 R_h=\sum_{j\in T} A_{hj}(0) f_j(0)/d=\alpha_h\rho,\qquad
 \alpha_h=A_{h1}(0)/d,\quad
 \rho=\sum_j\beta_j f_j(0),\quad
 \beta_j=A_{h_0j}(0)/A_{h_0,1}(0).
\]
Here $1$ in the area subscript means the first row, $h_0$ is any fixed outside helper, and $f_j$ denotes its forced sum on the line. The adjugate at zero has rank one because the line matrix has rank two. This proves the factorization. No replacement is collinear and the denominators are nonzero.

This last step matters for **joint** errors. The same survivor pair and output maximizing $|\rho|$ drive all six recipient sites. The adversary can hit the two most expensive helpers for a single output. Summing separate maxima without this check could give only an upper bound. In the undamaged case the four winning columns $4,8,13,17$ tie in magnitude at zero. The [Fourier inversion](fiftynine/poles.py) gives $\Gamma_8=8t,\ \Gamma_4=2-8t$ by reducing with $4t^3-4t=1$. The last two columns are the corresponding multiples by $-i$ and $\sum\beta_j=0$. The other cases each have a unique winning pair and column. The six off-line gaps to losing columns or pairs all exceed $0.1$ in the unweighted $R_h$ units at each of the 72 tests. At an axial line opposite sites of the same radius are reflections, so their absolute $\alpha$ agree. The finite test below retains every one of these ties.

## A sharp two-error decoder

For a winning output normalize a helper's local coefficients by multiplying by $\operatorname{sgn}(R_h)\varepsilon$. Define
\[
 C=\operatorname{sgn}(R_h)\,\frac54(Z_h-\varepsilon X_h-\varepsilon Y_h),\qquad
 U=\operatorname{sgn}(R_h)\varepsilon X_h+3C/5,\quad
 V=\operatorname{sgn}(R_h)\varepsilon Y_h-4C/5.
\]
Three phases force $(U,V,C)$ and four give
\[
 (U-6y/5,\ V+16y/5,\ C-3y,\ y).
\]
At zero $(U,V,C)=|R_h|(3/4,-1,5/4)$. Let $a_h$ be the one-error price and $b_h$ the optimal two-error price if confined to $h$. For either sign at small nonzero displacement these **exact normalized** prices are

| Surviving phases | $a_h$ | $b_h$ | Limits divided by $\lvert R_h\rvert$ |
|---|---:|---:|---|
| Three | $C$ | $C-V$ | $5/4,\ 9/4$ |
| Four | $5U/11$ | $(21U+V)/22$ | $15/44,\ 59/88$ |

For four phases, the zeroth and last entries force the minimum peak at $y_0=5U/11$. From there through $y_* = 5(U-V)/22$ the largest entry is $y$, and the second is $U-6y/5$. At the endpoint the zeroth and first become equal. The two affine lower bounds from adding the last to the zeroth or first entries cross there, so the minimum sum is $U-y_*/5$. These order statements hold with room for the uniform perturbations below. At zero the interval is $[15/44,35/88]|R_h|$. Both the ignored third magnitude and the sign margins at the endpoints are separated strictly. Linearity gives the intervening order.

For two errors anywhere the exact price for this column is
\[
 \max\left\{ \max_h b_h,\quad
              \max_{h\ne j}(a_h+a_j),\quad
              \max_{\substack{h\ne j\\ h\ \mathrm{has\ four}}}
                   \frac{11a_h+a_j}{6} \right\}.
\]
The three forced sites have uniformly negligible coefficients at a winning output and are omitted here. The first two bounds are immediate. For the last, $y+U-6y/5$ and $y+a_j$ are both lower bounds for every $y$, and their crossing gives $(5U+a_j)/6$.

For attainment choose all helpers at their one-error optima. Select a largest $a_h$ and let $z=\max_{j\ne h}a_j$. If the winner has three phases, its forced two largest entries or its largest plus $z$ already give the answer. If it has four, change *only this helper* to
\[
                  y=\min\{y_*,5(U-z)/6\}.
\]
This lies between $y_0,y_*$. The other sites contribute at most $z$ each, giving exactly the maximum above. The frozen control keeps every one-error optimum, replacing $b_h$ at four phases by $2a_h$ and dropping the last mixed term.

There is a useful general principle here. Once the sums are fixed, only a site having the largest one-error minimum can need a change for two errors. Every other site can keep its own minimax solution because the first site necessarily contributes at least as much as any of those peaks. The [physical check](sixty/polelimit_fault.py) uses this reduction but solves the resulting signed affine maximum directly, without assuming the order of slots or the displacement interval.

## Uniform control at equality

[Coefficient construction](sixty/polelimit.py) · [Secant intervals](../artifacts/campaign60/polelimit.json) · [Calendar](sixty/polelimit_front.py) · [All cuts and witnesses](../artifacts/campaign60/polelimit_front.json)

The equality and moving-cut statements below hold for the original bank throughout
\[
               0<|\varepsilon|\le 2^{-42}.
\]
We compare the scaled cap $c$ with $|\varepsilon|$ times the decoder price. Take $c\ge10^{-3}$ to cover all stable alternatives uniformly. Every fixed $c>0$ permits the same stable alternatives eventually. The interval proof gives secants on the whole closed interval, including limits at zero.

1. For each original point $x$ set $a=1/x^2+x/2$ and $K(b)=(\bar a b-\bar b)/(|a|^2-1)$, the inverse of $v\mapsto av+\bar v$. Use the exact LVIII velocity $v=K(\eta)$ and write the continued point $x+\varepsilon w$, $w=v+\varepsilon u$. The equation is
   \[
        u=K\left(w^2\left[\frac1{x^2(x+\varepsilon w)}-\frac14\right]\right).
   \]
   On the box with both components of $u$ bounded by $4096$ the map sends the box inside itself and its Euclidean Lipschitz bound is below $1/2$. This supplies distinct nonzero branches and enclosures for $u$. The cubic roots use 120 rational bisections. The subsequent operations use outward interval arithmetic at 44 decimal places.
2. Use exact first differences for the inverse $z$ and all products in $D$. For example, a relative secant $b$ divided by a factor $1+\varepsilon v$ becomes $(b-v)/(1+\varepsilon v)$. The row-sum norm of $E=D(0)^{-1}(D(\varepsilon)-D(0))/\varepsilon$ is bounded by $24$, and the largest entry of $\Gamma(0)$ by $10$. Thus $D$ stays invertible. Enclose the secant of $\Gamma$ by $-E\Gamma(0)$ with entrywise remainder at most $24^2\,10/(2^{42}-24)$.
3. Write $\det P_T=\varepsilon(d+\varepsilon d_2)$ by multilinearity. For $d_2$ use single row replacements by the quadratic remainder and double replacements by the secant velocities. Three replacements vanish because the first column is fixed. Similarly enclose $\Delta A=(A(\varepsilon)-A(0))/\varepsilon$. Every normalized denominator excludes zero. With $\Delta$ denoting a secant at zero, use
   \[
     \Delta Z_h=
       \frac{\sum_j [A_{hj}(0)\Delta f_j+\Delta A_{hj} f_j(\varepsilon)]-d_2 R_h}
       {d+\varepsilon d_2}.
   \]
   The first ledger saves the six site enclosures for every leading tie. It also bounds $|\Delta Z|$ for **all** columns by taking absolute values in this formula and using $|f_j|\le128$.
4. For stable triples every determinant has magnitude above $1/128$, every area at most $150$ and every $\lvert P_{ij}\rvert\le5$. Pad a smaller forced set by independent rows with prescribed zero sums. Then $|s|\le3\cdot150\cdot128^2$. The six pair normals have coordinate sum in absolute values at most four, $|\Gamma|\le32$, pair determinants have magnitude at least $3/5$, and the minimum affine triple determinant is $4/5$. Triple inverse row sums below $60$ suffice. These bounds give a scaled two-error price below $10^{-3}$, including all split losses and the extra-helper fallback.
5. For a line with $|\Delta Z|\le B$, the three-phase lift of a perturbation changes the normalized peak by at most $N|\varepsilon|$, $N=2(B+128)$, also allowing a zero fourth coefficient. Apply this bound in both directions. For two errors use $2N|\varepsilon|$. The frozen control uses the same bound on each local peak, twice that peak on four phases and the forced entries on three. The saved $N$ are at most $78104$. Every winning helper has $|R_h|>0.01$, so the affine slot-order comparisons above persist. The $0.1$ gap times the smallest recipient factor $15/44$ excludes every losing output or damaged pair. The calendar code also demands disjoint leading enclosures with a margin greater than $4\max N\,2^{-42}$ between competing inequivalent winning expressions.
6. For exact leading ties, take the largest enclosed secant when $\varepsilon>0$ and the smallest when $\varepsilon<0$. These are secants of the *absolute normalized price*. Keep all overlapping branches for a given maximum. Across different placements an identical surviving list on the same line means the same finite functions. All distinct lists that need ranking have disjoint extreme secants. No selected secant enclosure contains zero. At its exact leading cap the placement clears precisely when the signed correction is negative.

The first ledger uses denominator $10^{12}$. Its winning entries are survivor pair, column, $R_h,\Delta Z_h,\Delta a_3,\Delta a_4$. The calendar uses denominator $1320\cdot10^{12}$. Each key begins with line and contact, using a dash if undamaged. Subsequent fields give the helper class and its leading multiplier in units of $1/1320$. For an axial line the class is the radius number from zero. Each active term lists a pair and column, then triples of site, local price index and numerator over six. Indices $0,1,2,3$ mean $a_3,a_4,b_3,b_4$. Finite witnesses give prefix size, vulnerable sites, actual prefix, and omission. The 44-place interval calculation and integer comparisons constitute a reproducible numerical certificate with the stated arithmetic trusted. They are separate from the floating-point injection checks.


The [angular identity](campaign60_polelimit_tie.md) goes one order further. The two diagonal columns sum exactly to a plane term plus a multiple of the doubled angular phase. On the axial triples, 15 surviving output comparisons first resolve at order $\varepsilon^2$ in scaled price. Two errors can reverse the winning coordinate there.

## Information visible at each purchase

A question gives a vulnerability $S$ and a committed prefix $P$ of distinct helpers of size at most six. For empty $S$, test triples outside $P$ and take six helpers if some triple clears, seven otherwise. For nonempty $S$, test pairs outside $P\cup S$ and take seven if any clears. Otherwise buy eight if one site can be omitted, nine if none can. Add the repeat surcharge and the 18 primaries. For each question only the cheapest eligible omission can cause a price switch. The [calendar](sixty/polelimit_front.py) takes the union of the newly eligible prefixes at each successive opening, checking all $512$ vulnerabilities and $466$ prefixes.

There are three physically different comparisons.

* **Open** holds $c$ strictly between successive leading constants, then takes sufficiently small nonzero displacement.
* **At equality** admits $c$ equal to the exact leading constant too. Count distinct answer tables over open cells and these limits at one specified sign. The column headed **pooled** takes the union of both signs' tables. It does not impose a common decoder for both signs.
* **Moving cap** fixes a nonzero displacement of either specified sign in the uniform interval, then varies $c$ freely. This includes separations inside a window of width proportional to $|\varepsilon|$ around a leading threshold. At a finite cutoff itself the closed inequality agrees with the cheaper side.

| Erasures and errors | Open at start | Open through 1 | Open through 2–5 | Open through 6 | At equality through 6 | Pooled | Moving cap through 6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| One erasure, any tested model | 28 | 28 | 28 | 37 | 37 | 37 | 37 |
| Two erasures, one error | 36 | 118 | 118 | 127 | 130 | 133 | 145 |
| Two erasures, two on one site | 36 | 118 | 118 | 127 | 130 | 133 | 145 |
| Two erasures, two anywhere, frozen | 36 | 126 | 172 | 181 | 184 | 187 | 199 |
| Two erasures, two anywhere, optimized | 38 | 144 | 190 | 199 | 202 | 205 | 217 |

**Why the second purchase is the last new pair test.** Every leading two-error maximum has a certificate on at most two recipient sites. Keep its damaged contact and omitted pair fixed. Make all other recipients vulnerable, except any of those certificate sites originally using three phases. Extra fourth phases can be ignored, while the certified lower expression is unchanged. For the frozen control a fourth phase also only decreases the leading local extrema. Buy the remaining nonvulnerable recipients first, at most two purchases. The pair is now the sole legal two-site omission. The one-error and same-site versions require at most one purchase. With one erasure all recipients already have the same phase count. The nine undamaged triple tests still require six purchases, since a set of four free sites always contains a noncollinear triple. The observed moving-cap counts for two erasures and two optimized errors are $42,162,208,208,208,208,217$. The calendar verifies the same deadline pattern after splitting finite ties.

**Three genuinely new equality classes.** With two erasures and one error the leading cuts at $7.133697\ldots,8.913234\ldots,27.691288\ldots$ each produce a new table at each sign. For example, leave $gh$ and hit $i$, retaining pair $13$. With $S=abcdfi$ and commitment $e$, the leading helper $e$ has positive correction slope. With $S=acdefi$ and commitment $b$, the leading helper $b$ has negative slope. At the exact common cap the former clears only for negative displacement, the latter only for positive. At the lower open cell neither clears and at the upper one both clear. In contrast, the old $5.652630\ldots$ cut clears only for negative displacement across both reflected cases. Its two positive slopes still split the moving-cap order. Across the 126 original cuts, 66 clear only at positive displacement, 51 only at negative, six at neither and three split. Each of the 18 split moving cuts has two distinct finite values.

**The first new two-purchase distinction.** Take $c=11.29$ or $11.31$ under two erasures and two optimized errors. Only cut six, $11.305260\ldots$, intervenes. The counts at prefix sizes zero through six are $0,0,1,7,19,25,16$. The unique length-two question has $S=adfgi,\ P=eh$ and leaves only $bc$ for omission. The surviving pair $02$ at $a$ forces the third slots at both $e,h$ to carry the maximum in column 17. Total cost falls from 31 to 30. Either first purchase alone leaves an internal pair of equal radius available. This proves sharpness of the second deadline.

For the old $S=adefi,\ P=h$ question the two-error cut is $10.442095\ldots$. The adjacent caps $10.4$ and $10.5$ have identical starting tables and four distinguishing one-purchase questions. The original $5.64,5.70$ distinguish nothing in this new model. In contrast, restricting both errors to one site gives the $h$ question threshold $10.174734\ldots$.

## Did actual products predict the fault?

[Replay](sixty/polelimit_fault.py) · [All 120 damaged arrays](../artifacts/campaign60/polelimit_fault.json) · [Independent optimization](../test_composition60_polelimit.py)

For each of ten placements and both signs at $10^{-6}$ we replayed all six survivor pairs. The code constructs rank-one outer products in the original 36 monomials, enforces both output matrices, and injects signed errors of size $10^{-9}$ into the maximizing slots. The absolute residual tolerance is $10^{-5}$ per monomial. These finite numerical probes lie outside the small certified interval. Slot suffixes are zero-based. The values shown are maxima over the six pairs at the specified contact.

| Vulnerability and omission | Negative displacement | Positive displacement | What changes |
|---|---:|---:|---|
| $adefi,\ bc$ | 10.442056 | 10.442144 | $h2$ pairs with $f3$ on the left, $i3$ on the right |
| $adfgi,\ bc$ | 11.305216 | 11.305305 | $e2,h2$ win together on both sides |
| $bcdfhi,\ eg$ | 26.097648 | 26.097332 | Freezing one-error decoders would cost 26.332811 and 26.332484 |
| $abcdfi,\ gh$ | 13.178062 | 13.178078 | $e2$ remains active |
| $acdefi,\ gh$ | 13.178081 | 13.178059 | $b2$ remains active |

At positive displacement, $bcdfhi$ shows that the rebalance has a measurable effect even if one asks only for the largest coordinate error. At $\sigma=10^{-9}$ the error drops from about $0.0263325$ to $0.0260973$. The [phase comparison](campaign60_polelimit_phase.md) checks the remaining five placements.

## What are the new deep connections between the recurring lines that the past campaigns revealed?

A signed angular motion breaks the reflection symmetry at *first order in the scaled cost*. The cofactor factorization explains why a change to the number of physical faults becomes exactly a change to the number of prefixes one may need to inspect. Conversely, searching for the first prefix that isolates a switch predicts both faulty product addresses, the output coordinate and which sign changes its partner. The $eh$ witness and the $f3,i3$ exchange test these directions on the underlying multiplication.

The [bank optimization](campaign60_polelimit_phase.md) also supplies a reverse design test for geometric recovery. Projective separation controls the cost of surviving a two-slot inversion. Yet a continuum of banks with the same optimal leading price includes designs arbitrarily close to singular in that inversion. Charging projection-line separation resolves a defect hidden by the residue alone. Allowing site names changes the best angle at $e$ by a half turn without changing its projective line. The forced *sum* remembers that half turn. The [late disclosure](campaign60_polelimit_cap.md) asks how much of this information the installer actually needs.


## Reproduction and next checks

Use the repository Python environment from its root. Each module reads any dependencies from the campaign archives, so the two output directories are independent replays against the same source records. All seven generated pairs matched each other and the archive byte for byte. The independent suite checks 756 leading records at two nonzero displacements, compares all 15 residual output ties, solves the two-error linear program in the original monomials, and checks the menus against direct completion options across all 512 vulnerabilities.

~~~bash
mkdir -p /tmp/st60/a /tmp/st60/b
for code in polelimit polelimit_front polelimit_phase polelimit_fault polelimit_tie polelimit_cap polelimit_blind
do
  for run in a b
  do
    python -B -m composition.sixty."$code" --out "/tmp/st60/$run/$code.json"
  done
  cmp "/tmp/st60/a/$code.json" "/tmp/st60/b/$code.json"
  cmp "/tmp/st60/a/$code.json" "artifacts/campaign60/$code.json"
done
python -B -m unittest -v test_composition60_polelimit
ruff format --check composition/sixty/polelimit*.py test_composition60_polelimit.py
ruff check composition/sixty/polelimit*.py test_composition60_polelimit.py
~~~

For the next comparison, hold the new site-dependent bank fixed and vary the displacement at fixed angular clearance. Test whether the two active lines switch in the same order as in the direct product replay. Then use an absolute cap signal with uncertainty, instead of an exact level tag, and ask which extra first assignments would remove the disagreement. Recheck the two $dfh$ requirements in the *same* terminal history.

## Research omissions and constraints

### Policy restrictions

None arose in the nine-site comparison.

### Interrupted investigations

The session was interrupted during closeout. Both runs of every panel were already saved. The archive comparison, unit checks and final report were completed after resumption. No experiment here remains interrupted.

### Mathematical obstacles

The optimal continuous libraries minimize a leading coefficient for a fixed choice of phases. Some optima approach a parallel pair, ruling out uniform bounded remainders over the entire optimal set. Exact finite minimax design, including the first correction at the site-dependent optimum, remains open. See [the angular separation curve](campaign60_polelimit_phase.md#common-library-and-the-full-angular-price-curve).

### Technical limitations

The explicit interval applies to the original phase bank on the stated chart, with the stable-control allowance above. The enclosure arithmetic is trusted, without a proof-assistant verification. The physical replay at larger displacements samples the nominated placements and checks all survivor pairs at the indicated contacts. It gives no interval guarantee there. The site-dependent replay rounds the balancing root, while the extremal proof uses a certified bracket.

### Scope deviations

The [late disclosure](campaign60_polelimit_cap.md) question needed a timing and charging convention. A public tag of the true normalized level precedes the second purchase, and exact information arrives for completion after six. The private-dictionary control charges the union of all terminal histories. Policies for an uncertain absolute cap, or completion without any final disclosure, have different obligations. Input normalization, initial phases, distinct first commitments and direct linear readout stayed fixed. The angular identity and the hidden-law test extend the assigned erasure comparison. No result here changes the separate Coxeter receiver.
