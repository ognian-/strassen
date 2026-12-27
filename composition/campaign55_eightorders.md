# Campaign LV · The eighth pair

[Earlier orders](campaign54_orders.md) · [Prediction](fiftyfive/integral_protocol.md) · [Generator words](fiftyfive/_eightwords.json) · [Replay](fiftyfive/eightorders.py) · [Archive](../artifacts/campaign55/eightorders.json) · [Tests](../test_composition55_eightorders.py)

**The three access bounds hold simultaneously for rational readback. With integral readback we are within one scalar and one interchange at both sharp checkpoint bounds.** Neither rational witness can be made integral by replacing any one reading, even allowing an arbitrary cyclic order for its replacement. Buying one more reading on the *same last checkpoint* suffices. The [spatial experiment](campaign55_diagonalorders.md) obtains a related one-extra result with no moving order.

## Exact schedules

Use the [LIV six through fourteen label experiment](campaign54_orders.md#the-prices-that-can-be-attained-together) with 16 labels. At each cyclic root the physical mean offset on a signed population difference with vanishing seven-marginals reads $4^7g(S)$ for the last eight positions. Normalize by this public factor before pricing integrality. Coordinates are the 1,430 noncrossing matching products. The two sides of a complementary pair have the same sign here.

| Middle swap | Arithmetic | Readings | Interchanges | Checkpoints | With compulsory first step |
| --- | --- | ---: | ---: | ---: | ---: |
| Allowed | Rational | 1,430 | 1,422 | 179 | 180 |
| Allowed | Integral | 1,431 | 1,423 | 179 | 180 |
| Forbidden | Rational | 1,430 | 1,422 | 327 | 328 |
| Forbidden | Integral | 1,431 | 1,423 | 327 | 328 |

Start in identity order. Each hexadecimal digit names the left position of the next adjacent interchange, starting at zero. Dots separate batches. At the initial checkpoint read windows starting at $1,\ldots,8$. At every later checkpoint read the windows whose starting indices are one plus the swapped boundaries modulo eight. Every residue within a batch occurs at most once. The [two words](fiftyfive/_eightwords.json) give the rational cases. For the integral cases append **1** to the final open batch `cb87265` or **b** to the final frozen batch `ac9`. No new checkpoint is inserted. For compulsory service split off the very first move of the first batch and read its changed window there. This keeps the multiset of answers. The checker verifies the aggregate formulas from positive representatives at 2,896 and 5,264 rotated orders respectively, including both extra orders.

The unrestricted lower bounds count eight initial answers, at most one new direction per interchange and at most eight directions per checkpoint. For frozen halves use [LIV's integral band theorem](campaign54_orders.md#why-the-frozen-boundary-costs-so-much). At $t=\min(|S\cap A|,|S\cap B|)$ up to $0,1,2,3,4$ the cumulative ranks are $1,50,450,1234,1430$. Only three windows per checkpoint lie beyond $t=2$, so 980 independent such readings force 327 checkpoints. The frozen witness uses $1,49,400,654,326$ at the five respective levels. If the checkpoint after the first move is compulsory, the first two checkpoints together can supply at most nine directions or only four beyond the frozen band. This proves both increased lower bounds independently of integrality and total motion.

## Why one exchange fails and one addition works

Let $A$ be the original square measurement matrix and $d=|\det A|$. A fixed legal order extension yields a new row $w$ with primitive relation $yA=dw$. In each case $d>1$ and $\gcd(d,y_0)=1$. Cramer's rule gives an absolute determinant $|y_0|$ after replacing the first mask 510 by the new mask. The two adjugates and a Bézout identity supply the integer decoder on the union of the readings. The original multipliers are exactly $d$ since $y_0/d$ in reduced form is a required readback coefficient. The [archive](../artifacts/campaign55/eightorders.json) includes the complete integers.

| Route | Digits in $d$ | New mask | Digits in the second minor | Possible unit exchanges modulo $2^{40}$ |
| --- | ---: | ---: | ---: | ---: |
| Open | 72 | 16,862 | 73 | 0 |
| Frozen | 58 | 61,665 | 59 | 0 |

For a replacement by any mask row $v$ at any position $j$ the unit test requires $(dvA^{-1})_j\equiv\pm1\bmod 2^{40}$. We evaluated all $6435\times1430$ pairs modulo complement per route. Neither witness admits a single exchange. All available windows along either unextended word already occur among the paid readings. Therefore both added costs are minimal *when retaining these schedules and answers*. We have no exclusion for arbitrary routes attaining the same three bounds integrally. In particular cuts of the same length can change many measurements together.

The words were found by binary elimination in batches. For the frozen search separate the first three levels and the remaining quotient, discard cross-block entries during the search, and retry suffixes to spend the remaining window quotas. The emitted words are verified on the full matrices. A development search replacing an intermediate batch while fixing its neighbours reduced floating determinant estimates but became numerically singular. It supplies no exact exclusion. The single-exchange proof and the appended solutions use exact arithmetic.

## Reproducible large minor proof

[Shared helper](fiftyfive/_oddminor.py) · [Other uses on spatial probes](campaign55_diagonalorders.md)

Here is a way to certify a determinant and a second minor together. A singular value decomposition proposes an integer matrix $Q$ by rounding the right singular vectors after scaling by $c=2^{28}$. Define $G=Q^\top Q-c^2I$ and $E=G/c^2$. Check the maximum absolute row sum of $E$ is below $1/2$. For $|x|<1/2$, $\log(1+x)\ge x-x^2$. Therefore
\[
  \det(I+E)\ge 1+\operatorname{tr}(E)-\sum E_{ij}^2=:u>0,
  \qquad
  |\det A|^2\le\frac{\prod_j\|(AQ)_j\|_2^2}{c^{2n}u}
\]
by Hadamard on the columns. The checker evaluates the integer square-root upper bound $H$ using exact products. There is no tolerance test.

An odd determinant permits binary elimination and the iteration $B\mapsto 2B-BAB$ for the inverse modulo $2^{20}$. From $r_0=w$ choose $b_i=r_iB\bmod 2^{20}$ and $r_{i+1}=(r_i-b_iA)/2^{20}$, checking exact divisibility. This gives a lift of $wA^{-1}$ modulo a large power $m$ of two. Rational reconstruction proposes a denominator $d$ and centred integer numerator $y$. Check that every coordinate of $yA-dw$ has magnitude strictly below $m$ by the entry bound. The lifting congruence now proves exact equality. The gcd of $d$ and all entries of $y$ is one, so $d$ divides $|\det A|$. The certificate requires $H<2d$, forcing equality. A further inverse iteration gives the exchange test modulo $2^{40}$.

Dense integer products use double arithmetic only when even the sum of absolute products fits in 53 bits. Larger entries are split into limbs. Determinant bounds and reconstruction use arbitrary integers. The [tests](../test_composition55_eightorders.py) compare the lifting procedure and all replacement residues with direct small determinants and adjugates. The two full schedule counts are also checked directly by following all cyclic windows at all checkpoints.
