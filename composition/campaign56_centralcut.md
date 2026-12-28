# One supported motion works on an unbounded family

[Forecast](fiftysix/cuts_plan.md) · [LV drawing and boundary](campaign55_peripheral.md) · [Calculation](fiftysix/centralcut.py) · [Data](../artifacts/campaign56/centralcut.json) · [Tests](../test_composition56_centralcut.py)

In the same four marked cells take the following closed walks. The letters in the middle column name actual vertices. Use the same collapsed tree, clockwise boundary and chronological Artin convention as in LV.

| Walk | Edges in order | Word |
|---|---|---|
| Outer | ABCDEFA | $P=lrmb$ |
| First | ABCDEFDBFA | $X=lrmbm^{-1}$ |
| Intermediate | ABCDBFDEFA | $Z=lrb$ |
| Last | ABFDBCDEFA | $Y=lm^{-1}rmb$ |

The last three use each of the same nine directed edges exactly once. Set $W=rmb$. Apply $\beta=(\sigma_3^{-2},\sigma_2^{-2})$ in that order. On the four meridians it preserves $P,l,W$ and sends $m$ to $W^{-1}mW$. These statements follow by substituting $(x,y)\mapsto(y,y^{-1}xy)$ at each negative step. The motion is pure and can be supported inside the old disk. It follows that
\[
  \beta^q(X)=X_q=lW^{1-q}m^{-1}W^q,\qquad X_1=Y .
\]

At every binary string replace each zero by the outer circuit and each one by $X$. The same four crossings turn this into the corresponding string using $Y$. Edge counts agree. These loops are cyclically reduced, and the occurrences of $l$ divide the free word uniquely into blocks up to cyclic shift. The input therefore gives exactly the binary necklaces, and its image is freely distinct whenever a one occurs. This includes the repeated powers of the original power partners. There is no general claim about the Fourier powers after arbitrary insertions. The finite replay counts the necklaces through length seven. The separate LV control reconstructs the 90 positive and 348 excluded free comparisons with the original choice of charts. Those 90 positives allowed the chart and motion to depend on the comparison.

## A signed obstruction to sharing

On words of total winding $(1,1,0,1)$ let $d_i$ be the sum over occurrences of $i^{\pm1}$ of their signs times the preceding $m$ winding. Set
\[
 D=(d_r-d_l,\ d_b-d_l).
\]
Free cancellation preserves each sum. Moving the origin subtracts the same prefix winding from all three entries because the total central winding is zero and the other three windings are one. Thus $D$ survives even an unbased measurement.

Each pure substitution $i\mapsto g_i i g_i^{-1}$ acts by a **translation** on this whole slice. Indeed the conjugator contributions cancel for $i\ne m$ except for the prefix shift of its central letter by the $m$ winding of $g_i$. For $m$ the two traversals of $g_m$ occur at heights differing by one with the sign of that occurrence. The residual is proportional to the total $m$ winding, hence zero. Consequently the shift is the difference of the corresponding conjugator windings relative to $g_l$.

Here $D(X)=(0,1)$ and $D(Y)=(-1,0)$, so $D(X_q)=(-q,1-q)$. Every power is different even freely. Simultaneous pure motion preserves the difference. A single one-sided pure motion cannot send $X$ to $Y$ and $Y$ to $X$ in separate cases. Their required shifts are opposite. The inverse word handles the reverse comparison when allowed. In contrast $D(Z)=(0,0)$ separates the two stages of the forward motion.

## Feeding the same observations back into two instruments

Use the negatives of the two measured shifts as inputs to a **specified** common fourth-root lift on the first two elliptic factors of the [quarter-turn experiment](campaign56_quarter.md#one-meridian-and-its-reverse). Compare a shared orientation $(q,q)$ with reversal $(q,-q)$. Their effective exponents are $0$ and $2q\bmod4$, since the two factors have opposite complex signs. Move the reference quartet by that effective exponent. In the first case the multiplier is $M=2^p$ for $p\ge2$. The second costs $2M$ at odd $q$ and $M$ at even $q$. At even $q$ both factors rotate together by zero or a half turn, preserving the fixed divisor representatives. At odd $q$ use the two moving orbits and the divisibility argument of the quarter-turn experiment. In particular a nontrivial physical motion can have zero effective turn. This test transfers an integer observation, without identifying general pure motion with the elliptic action.

For a separate [transport test](campaign56_transport.md), assign $l,b$ the identity, $r$ the pilot's $B$ and $m$ its $A^2$. Compose in traversal order. The first and last walks send $e_2$ to $e_4$ and $-e_4$ respectively, whereas both squares have identity transport. Thus the frame detects the first exchange while missing a doubled distinction retained by the free words. The Artin relations are checked on the actual meridian substitutions. The two frame maps represent free meridians and are not assumed to be adjacent braid generators.

A next test can hold $D$ fixed while varying the order of central excursions. Compare true supported lifts, their frame transports and two fixed reference permutations before admitting any new turn costs.
