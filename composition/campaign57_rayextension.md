# A million longer assignments challenge the exact moment test

[Forward test](fiftyseven/rayextension.md) · [Earlier distinction between signs and moments](campaign57_raykeys.md) · [Component construction](fiftyseven/rayextension.py) · [Moment and independent-set census](fiftyseven/_moments.cpp) · [Tables](../artifacts/campaign57/rayextension.json) · [Separate checks](../test_composition57_rays.py)

The forecast of a failure on the next two sizes was **refuted**. With size and component public the third and fifth signed moments jointly determine the entire antisymmetric Laurent polynomial on all the assignments below. In particular these two integers suffice to decide the sign at every specified positive argument and the complete list of adjusted crossings. This is a finite sufficiency result. It does not answer the [original and primitive pricing problem](campaign57_raykeys.md).

| Switches | Sites in each component | Assignments | Distinct keys | Keys with multiple assignments | Keys with different antisymmetric traces |
|---:|---:|---:|---:|---:|---:|
|12|7|256|239|11|0|
|26|15|16,384|16,193|109|0|
|40|23|1,048,576|1,047,107|919|0|

For size $k$ use the same two blocks and chord, the directed seven-step transfer and component $j=0,\ldots,6$. Observe every independent set on the cycle of length $(4k+1)/7$. Write $v$ for its successive increments before multiplication. The measured exponent for an independent set $I$ is
\[
             \sum_{i\in I}v_i-\sum_{i\notin I}v_i.
\]
This is exactly $x^{-S}T(x^2)$ including for the longer components. The sign of the comparison at $x>1$ is the sign of the difference from the reciprocal. The full component determines only some of the physical switches. Each adjacent energy difference sees either no variable entry or one block, and distinct variable differences in a component use disjoint blocks. Six components use 5, 11 or 17 active switches respectively and one uses an extra switch. In each case the number is at most $k/2$. Every assignment therefore admits a balanced completion on the other switches. The test deliberately includes every orientation. The 12-switch row uses a larger population of assignments than the canonical pairs of the earlier experiment.

To obtain moments, carry the first six coefficients in exponential generating form through the two-state transfer. A translation by $t$ sends moment $m_j$ to $\sum_{\ell=0}^j\binom j\ell t^{j-\ell}m_\ell$. An unselected site may follow either state and contributes $-v_i$, while a selection requires a preceding omission and contributes $v_i$. Trace over the initial state. Moment orders up to five fit in signed 128-bit arithmetic. Even the loose bounds $2^{23}$ histories and sum of magnitudes at most $23\cdot26000$ suffice. Use the resulting signed third and fifth moments as exact keys.

For every repeated key compute the full antisymmetric polynomial independently. Split on the first site. If omitted, use the path on the remaining sites. If selected, pay its weight and remove both neighbors before computing the path. Normalize the resulting exponents, subtract the reciprocal and compare the entire sorted list. No probabilistic equality check is used. The output columns give size, component, count, number of keys, repeated keys, nine failure counts and the first complete witness for each failure when present. The failure counts track a changed first moment, a changed polynomial before and after adding the first moment, then changes in far sign, sign at two or equality, each without and with the first moment. A second implementation recomputes all seven small component tables and the first 26-switch table by exact transfer multiplication. Direct subsets, reflected components and full balanced completions are further controls.

An open question is whether bounded local moments suffice on every such component. The number of repeated keys increases, yet here each exact collision is harmless for the antisymmetric trace. It may still be costly to find the required placement from unnamed energy readings.
