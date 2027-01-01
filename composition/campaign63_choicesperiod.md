# LXIII · How short can the repeating payment rule be?

[Forecast](campaign63_choicesforecast.md) · [Three-rank upper bound](campaign61_choicesrot.md#every-triple-of-four) · [97 parameters](campaign62_choicesrot.md#the-ternary-rank-persists-with-only-one-repeating-fee-template) · [First schedule](sixtythree/choicesperiod.py) and [words](../artifacts/campaign63/choicesperiod.json) · [Smaller increments](sixtythree/choicesperiodfine.py) and [words](../artifacts/campaign63/choicesperiodfine.json) · [Per-template cap](sixtythree/choicesperiodtail.py) and [words](../artifacts/campaign63/choicesperiodtail.json)

Use the triple-of-four renewal with $q$ optional versions at each vertex. After each fee the offsets in increasing order receive increments proportional to $(2,1,1)$ repeated, for fees strictly between zero and one half. Pack each integer cell by preserving its sum with at most one interior coordinate and otherwise using endpoints. The time and total are supplied. The general upper bound on the number of continuous coordinates for the price curve is $r-1$ where
\[
                       r=3q-\lfloor2q/3\rfloor.
\]
To reach this dimension by one repeating positive template **at fixed raw fee sum and length**, the template needs at least $r$ entries. Indeed the raw sum is a nonzero linear functional with positive occurrence counts on the used entries. The fixed-sum fee domain has at most one less dimension and the finite update is piecewise affine.

This minimum period attains the full dimension for **every $q=1,\ldots,15$**. As before the last copy may be stopped early. In particular the unrestricted dimension is now sharp also at 13, 14 and 15, with **30, 32 and 34** coordinates respectively.

| $q$ | Template entries | Length | Trial |
|---:|---:|---:|---|
|1|3|25|direct|
|2|5|117|first|
|3|7|244|first|
|4|10|1,401|first|
|5|12|1,718|first|
|6|14|2,046|first|
|7|17|13,016|smaller|
|8|19|6,975|first|
|9|21|5,915|first|
|10|24|34,228|smaller|
|11|26|19,823|first|
|12|28|15,385|per-template cap|
|13|31|69,827|smaller|
|14|33|38,892|per-template cap|
|15|35|37,178|first|

## How the test controls every occurrence

At one version use the template $(3,96,121)/1009$. The [forward calculation](../test_composition63_choices.py) gives packed offsets $(1888,2134,3030)/1009$ and derivative
\[
          \begin{pmatrix}30&28&26\\5&4&6\\1&0&0\end{pmatrix}
\]
of determinant 64. Paying another $1/1009$ leaves all three free positions in separate cells.

For the other cases use the denominator $Q=1,000,000,007$. All offsets are integer multiples of $1/Q$. At a step neither a shifted value nor any sum of residues in an occupied cell may lie exactly on an integer. A rejected trial proves nothing. Otherwise the occupied cells, carry pattern and output rule are constant on a neighborhood of the entire finite word. The derivative of each incoming offset goes to the unique nonconstant output in its cell. All integer outputs have derivative zero. This also handles a changed ordering inside a cell since its sum, rather than its internal order, is used.

Propagate final output indices backwards through these maps. For fee occurrence $j$ the contribution consists of the weights $2,1,1$ at the final descendants of those ranks. Add the entire contribution to column $j\bmod r$. If every index has merged, all earlier occurrences contribute $4q$ at one index, with their actual phase counts. In particular **one may not rank before identifying the occurrences**. Write $C$ for this folded matrix, $a$ for the numerators of the template and $x$ for those of the final offsets. The checker records $C,a,x$, every column sum and $x\equiv Ca\bmod Q$. The recorded sums are $4q$ times the occurrence counts. In all successes $C$ has rank $r$ modulo 101, hence over the rationals. A further common fee $1/Q$ preserves those independent columns. Expanding the equal fees into independent controls cannot decrease rank, and the same upper bound still applies at fixed sum. Thus the comparison with unrestricted histories is on the **same physical word**.

On a sufficiently small open box in the fixed-sum hyperplane these histories give an injective affine parameterization by $r-1$ coordinates. Distinct packed offsets give distinct budget prices by the [original price test](campaign60_choicesrot.md). Restricting the service to this box gives the continuous lower bound by invariance of domain. The common positive continuation tests the same separation one step later.

At 7, 10 and 13 the first bounded search never reached the required number of occupied cells. Smaller increments led directly to full rank. At 12 and 14 the best ranks in the two bounded passes were 27 and 31, short of 28 and 33. The earlier 97-entry witness at 12 provided an independent check on the problem. The first two searches spent most of their rank tests on a single template. Limiting each new template to eighteen rank tests closed both gaps with 37 and 60 rank tests overall. One cannot infer a rank upper bound from failing to find a word, even if the required number of occupied cells was reached many times.

## A weaker linear-size rule that always transfers

There is a useful exact converse when what repeats is a **change** to an installed history. Take any strict positive unclipped history with unrestricted derivative rank $r$ and the same rank after the specified next payment. It admits a partition into exactly $r$ consecutive blocks such that changing all fees in a block by the same increment attains the full rank. Conversely such a rule certifies unrestricted rank at least $r$.

Indeed take consecutive partial sums of the unrestricted derivative columns. They span the same column space and the final total is nonzero by positivity of the column sums. Complete this final sum to a basis using $r-1$ earlier partial sums. Sort their dates and difference consecutively from zero. The resulting block sums are still a basis. The continuation preserves it since its map on that image is injective. The raw fee sum constraint removes exactly one dimension. The same proof applies with any prescribed order of the fee positions before forming blocks.

For example, the old 97-entry witness at 12 therefore admits a **28-control perturbation** even if increments are required to repeat on the old periods. Apply the argument to the 97 folded columns in phase order. That permits 97 different base fees, whereas the new strict test requires the fees themselves to repeat from a much shorter template. The difference matters when a controller is installed before the history is revealed. Whether strict periods linear in $q$ suffice for all $q$, and the unrestricted rank in general, remain open.
