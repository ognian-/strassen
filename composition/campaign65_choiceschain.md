# Eight consecutive shortest periodic renewal panels

[Forecast](campaign65_choicesforecast.md) · [Earlier strict derivative](campaign63_choicesperiod.md) · [Jumps by three](campaign64_choicesgrow.md) · [Implementation](sixtyfive/choiceschain.py) and [full matrices, prices and prefixes](../artifacts/campaign65/choiceschain.json)

For the triple-of-four renewal let $r(q)=3q-\lfloor2q/3\rfloor$. A **single 21-entry fee array** attains the full fixed-sum dimension at every $q=2,\ldots,9$. Use exactly its first $r(q)$ fees, repeatedly, starting at phase zero. The history can stop part of the way through a repetition. A second design preserves the original one-version fees and works through six. Conversely the earlier array succeeding at 9,12,15 already carries six consecutive successes on **truncation**. A previous payment need not be revised when the number of versions changes by one.

| Versions | Period | New consecutive history | From original three fees | Earlier 35-entry array truncated |
|---:|---:|---:|---:|---:|
|2|5|156|131|173|
|3|7|331|257| |
|4|10|1828|3777|1894|
|5|12|1966|1759|2108|
|6|14|2379|2124|2672|
|7|17|12534| |10141|
|8|19|6711| |7152|
|9|21|6789| |7112|
|10|24| | | |
|11|26| | |17907|
|12|28| | |15385|
|15|35| | |30300|

The first two constructions stop at the first missed extension in six trials. For the last column take every initial segment ending at a required period through fifteen. A blank is no certificate. In particular at three the truncation reached rank six and at fourteen it reached only 32. The two forward constructions use denominators $1,000,000,007$ and $1,009,000,000$ respectively.

For every cell insist on strict shifted entries and strict total residue before taking the ordered endpoint update. Fold the derivatives of the unique interior carrier of each cell back into their paid period columns, using the [same strict replay](campaign63_choicesperiod.md#how-the-test-controls-every-occurrence). For each fee, summing that column gives four times the number of versions times its multiplicity. Applying the derivative to the fixed list recovers each final residue modulo the denominator. The rank modulo 101 equals the period, both before and after the same continued fee of one numerator unit. Every fee actually occurs.

On a common open box these strict derivatives coexist. Keeping **eight** raw history sums fixed imposes eight independent constraints, witnessed by the newest exposed columns. The final length-21 derivative is injective, so these joint observations have dimension **13**. If the observations themselves through $q=8$ must be preserved, those 19 fees are fixed and there is exactly **one** direction at nine after fixing its raw fee sum. Conversely if only the final price schedule is constrained by its own sum, the usual full dimension is 20. Simultaneous reuse and simultaneous freedom have different costs.
