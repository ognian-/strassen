# LIX · Two bits to quote a multiplier, twenty-three to set the coefficients

[Algebra of the installation](campaign59_cyclic.md) · [Prediction](fiftynine/participants.md#held-sign-family) · [Inputs](fiftynine/_signs.py) · [Phase test](fiftynine/orientations.py) · [Record](../artifacts/campaign59/orientations.json) · [Independent replay](../test_composition59_cyclic.py) · [Noisy measurements](campaign59_anchors.md)

## Hiding just the edge signs

Keep these 24 active products in the indicated cyclic order, indexed from zero.
~~~text
1 11 18 20 25 7 22 16 5 27 14 12 0 19 10 24 21 15 26 8 13 23 6 4
~~~
Keep every orientation with positive total sign. The observer knows the directed incidence, the installed 49 and the method of polarization. The hidden context is which signs were used to build the products. The value in question is the **integer readout price** for the inserted turn. A sender who already knows the signs can send a quote before use. Another receiver must acquire measurements at stated addresses. We charge these separately.

For this held order the 48 directed monomials $a_u b_v$ and $a_v b_u$ are independent modulo the 77 standard products, by full rank modulo 1009. Thus **every** sign pattern satisfies the independence condition of the cyclic formula. Both directed terms at the edge from 12 to 0 lie in the interior space. The other 46 are independent even modulo all outer forms tensored with the local eleven-space. This gives a common exterior rank of 23, independent of signs, for the 101-product lists. On the first maximizing order the same 48-column test gave only 47 modulo 1009. We used the held order for the all-sign inference.

The order of the cyclic quotient is always $C=2^{24}-1$. The actual prices are as follows.

| Invisible divisor $g$ | 1 | 3 | 241 | 273 |
|---|---:|---:|---:|---:|
| Number of sign words | 8,388,576 | 16 | 8 | 8 |
| Turn multiplier $4C/g$ | 67,108,860 | 22,369,620 | 278,460 | 245,820 |

To count, represent edge signs as $s_i=\theta_i\theta_{i+1}$ with vertex signs $\theta_i$ modulo simultaneous reversal. The formula splits by inner label. Compute the local gcd distribution on the 7, 5, 6 and 6 vertex sets. Combine by taking the gcd of the four results, then divide counts by two. This yields exactly **32** non-generic words. The archive keeps their vertex masks with $\theta_0=1$. The following prices are worst-case statements, even though a constant prediction would be extremely accurate under the uniform law.

## What must be disclosed before quoting?

* **Informed sender.** Four distinct numbers cost exactly two fixed bits. The forecast of at most four bits was loose. Configurations within a single price class are indistinguishable by **any** of the tetrahedral multiplier observations because these factor through $d$. Height one reveals exactly $d$.
* **Individual sign measurements.** At a maximizing word with $g=273$, flipping any two edge signs changes $g$ to one. This includes all 140 exchanges of opposite signs at the displayed witness, so even the sign count can be preserved in the example. With total sign public any 23 signs suffice. On the maximizing word, if two are unobserved, flipping those two preserves the transcript. The price is **23** even adaptively. In the fixed order the final required sign arrives at observation 23. At every shorter prefix the obstruction is an actual pair of physical banks.
* **Products of selected signs.** Flipping every vertex sign in one inner label preserves all prices by the four congruences. Modulo global reversal there are three independent such changes. In each label read the relative vertex signs to one reference by products of intervening edge signs. This costs $24-4=20$. Conversely every transcript of $t$ parity tests leaves at least $2^{23-t}$ words, including when tests are chosen adaptively on that transcript. A maximal discount occurs on only eight words. Thus **20** is also necessary.

## What must be disclosed to read the products?

Choose the edge **entering** site $a$ and call this an anchor. The rational coefficient of either of its two products for unscaled inserted output $r$ is
\[
    -\frac{1}{4C}\sum_{d=0}^{23}2^d\theta_a\theta_{a+d}W_{r,w_{a+d}},
\]
by going once around the recurrence. This is measured in a public frame, including the sign and normalization. For any one scalar coefficient, every nonzero digit position reveals the relative sign to its anchor. Indeed if two choices differ, divide their difference by twice the lowest differing power. The result is odd. Conversely only those positions are visible.

The entries at output rows 3 and 15, using zero-based outer then inner order, cover all 24 positions. No other pair covers all positions without an anchor. A single entry covers at most thirteen, leaving a nonanchor vertex that can be flipped. At a maximizer this changes the price. Thus **two scalar coefficients at one anchor** suffice even for the full edge word, and one cannot even quote the price in the worst case.

In the reverse direction a table of exact unscaled rational readouts must therefore distinguish all $2^{23}$ sign words. The same holds for any common clearing multiplier. A price message alone leaves different readouts. Even on the largest price class an informed sender needs 23 further fixed bits in the worst case, if the receiver has no other access to signs. The first pair's coefficient vector already imposes this at a commitment to its coefficients. If the receiver can store the purchased values and defer all linear combinations, that date moves with the readout.

Here each sign or parity test supplies a bit. Each exact scalar coefficient has a much larger alphabet. The [precision experiment](campaign59_anchors.md) prices the loss under a physically different permission, observing such coefficients to bounded absolute error.
