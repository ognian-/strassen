# Find the clock and the three laws with one unreliable input

[Forecast](campaign65_pivotforecast.md) · [Law geometry](campaign64_pivotblind.md) · [Exact transported operators](sixtyfive/pivottime.py) and [all short receptions](../artifacts/campaign65/pivottime.json)

Take the [orthogonal anonymous experiment](campaign64_pivotblind.md#reverse-test-on-exactly-three-unpaired-laws). Assume the common $U=L_u$ known. Use the transported complex octonion products of that calculation. The second plane $W$ is common to the three distinct laws. In a reference law choose a null imaginary second line $h$ with that plane and perpendicular to $u$. Its three transported labels and products are
\[
 h_i=(1+c_iU)h,\qquad B_i=L_h(I-c_i U).
\]
Here the first expression denotes application of the linear operator $I+c_iU$. Normalize the labels in this manner without disclosing the $c_i$. Only the resulting unordered triple is due. The proof uses the label recovered up to line in the reference law and the measured common planes.

On a common complement $D$ of $W$, move each operator as $(B_i+\zeta I)|_D$ with one unknown scalar clock $\zeta=\sum_{j\ge1}a_jt^j$. Near zero the planes are graphs over $W$, since $B_i:D\to W$ is invertible. Their maps to $D$ are **exactly** $\zeta(B_i|_D)^{-1}$. On one preinstalled input $x$ and one purchased degree $j$, the report is blank if this coefficient vanishes. Otherwise invert the coefficient and apply it to the quotient of $x$. Report the three projective outputs without pairing them between inputs, using a distinct symbol for a zero vector. This is a coefficient of a graph followed by inversion, not an inverse power series. It gives the same reports as $B_i x$ at every occupied degree. One entire physical input can be dishonest on any subset of its visits, even on a degree with zero coefficient.

Return the least occupied degree $1\le r\le R$ and the three laws. Four installed inputs suffice before $W$, and three suffice after it. The [geometric proof](campaign64_pivotblind.md#one-late-visit-two-early-purchases) shows that among four distinct $1+t v$ at most one satisfies $Ux\in W$. On every other input the $c_i$ can be read separately by ratios in the line spanned projectively by $L_h x,L_h Ux$. One specified early input can be made uninformative for the law. At least three informative inputs are necessary, by splitting two competing triples across two positions and making all other coefficients zero. Repeated visits to an untrustworthy input do not remove this obstruction.

| Timing of all charged visits | Worst purchases |
|---|---:|
| Fixed before $W$ and the clock | $4R$ |
| Fixed after $W$, before the clock | $3R$ |
| Adaptive after $W$ on the same advance stock | $2R+1$ |
| Given the leading degree on arrival with $W$ | 3 |

In the first two rows try a monomial at each individual degree. At that degree alone the original installation lower bound applies. Conversely majority on three informative positions works at each degree, simultaneously resolving blank reports.

Adaptively, use two good inputs in increasing degree. On agreement accept their decoded reply. On disagreement visit the third. The third is now trustworthy forever, since the disagreement locates the bad input in the **first pair**, and it resolves the disputed coefficient. Thus the price is at most $2R+1$. The archive checks all occupancy patterns through five, both triples, all choices of faulty port and arbitrary words on the bad port from the two triples and blank. Other invalid replies can be decoded as blank. The rule uses only equality of decoded replies, so arbitrary false triples cost no more.

For sharpness take the honest monomial at $R$. Each degree needs two visits to distinct inputs along this transcript. Otherwise hide an earlier nonzero term on the only visited port, or change the final triple and falsify its only report. If the total worst price is $2R$, every degree is tested on just two. At the final query give the alternative reply instead. Either the original monomial lost that port or the alternative lost the first tested port on that degree. The other degrees are identical, also on the two ports which could lie. This works even for arbitrary order of queries and possible early geometric failures. It is the same last-query obstruction as the [Walsh lower bound](campaign65_choicesboth.md). With no finite bound on the leading order, finitely many queried degrees can all be empty. A declared single erased port instead of a substitution needs only two geometrically informative installations and one visit per degree if its identity is supplied before visits.

## Why the measurement convention matters

Every one of these transported labels undergoes a common orthogonal nilpotent shift with its companions. Their inner products within each law are fixed, including for several labels, and their operator planes stay fixed. Thus pair traces alone in the measured comparison cannot be substituted for genuine mixed readings. Conversely a good mixed port acquired before the degree is known still separates all three laws once the first nonzero coefficient is located. The check constructs each product matrix from the transported frame, with four different choices of $h$, verifying the predicted failed port and all remaining separations. The bad geometric port has exactly equal vectors, not just equal norms. The earlier opposite-chart control requires adjusting the inputs by conjugation when the side changes. On $1+t v$ that replaces $t$ by $-t$, so the distinctness and the bound of one exceptional position both survive a known side correction. An independent unknown side per visit or different clocks on the three graphs would require a different decoding argument.
