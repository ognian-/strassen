# LXI · One failed step changes who sets the price

[Forecast](sixtyone/displaced.md) · [Code](sixtyone/displacedmoves.py) · [All clients and obstructions](../artifacts/campaign61/displacedmoves.json) · [Independent test](../test_composition61_displacedmoves.py)

Under [the anonymous gallery tariff](campaign60_renewmotion.md), allow one of the commanded right multiplications by $S,T$ to do nothing, silently. Keep the **fixed** plan, the first reading at the origin and at most one step between readings. The real client observes one normalized scalar, with arbitrary error at most $10^{-3}$. The other clients use the same integer factors before normalization and read the [two specified reductions](campaign60_renewgalleries.md#one-installation-for-two-observers). Each full client wants the original chamber's matrix. Equivalent central lifts count once. Hidden failure is a change to the whole remaining trajectory. It can destroy information permanently.

For a real sign decision the sharp fixed prices are as follows. The same prices apply if the sign is an ordered alternation with unknown first term, the second term presumed opposite, and the next terms prescribed by that order. One need only identify the first sign. The table charges readings separately from later installed scalar products.

| Order | $10000t$ | Stationary chamber | Sound movements | One hidden failure |
|---|---:|---:|---:|---:|
| 5 | 11 | impossible | 5 | 8 |
| 5 | 31 | impossible | 2 | 3 |
| 6 | 11 | impossible | 2 | 3 |
| 6 | 31 | 1 | 1 | 1 |

Under height four, **one common fixed plan** that recovers the full matrix on each of the twelve clients now costs **nine**. Eight suffice for the sign on all twelve or the full matrix on the four real clients. All these prices hold with compulsory movement or with allowed pauses. With every step sound, five recover the full matrix on all twelve. The difference at eight arises entirely from histories sharing their sign.

## Losing a step reverses the future path

Use the [earlier notation](campaign60_renewmotion.md#a-very-narrow-angular-margin). The four probes $V,W_+,W_-,U$ use, respectively, the pairs of integer input factors

$$
 ((1,1),(1,-1)),\quad ((4,3),(3,-4)),\quad
 ((3,4),(4,-3)),\quad ((0,1),(1,0)).
$$

At relative position $h_a$ a generator changes the subscript by one. The direction is determined by the generator and parity of $a$. Write the planned increments $d_j\in\{-1,0,1\}$, with zero meaning no attempted step. If step $k$ fails, the actual increments are $d_j$ before $k$, zero at $k$, and $-d_j$ after it, since the parity is then opposite. A start at $h_i$ gives positions $h_{i+(-1)^i a}$. A wrong turn and an erased scalar therefore have different geometry.

The earlier [stationary impossibilities](campaign60_renewgalleries.md#a-real-obstruction-under-any-number-of-scalar-readings) still apply in the alternating control. On the rival origins of equal parity, reversing both signs reverses the scalar difference without changing its magnitude. Failure of the first command consequently rules out two readings whenever staying in place fails. For the two middle rows of the table use $V$ three times on intended increments $-1,-1$. At six and 31 use $U$ once. The movement-free obstruction and the height-four success checks involve the actual scalar errors with independent rivals allowed to have different failed steps.

For the first row consider equal-parity origins two places apart with opposite signs. Their five critical midpoints translate by $\pm a\bmod5$. A single real scalar can separate at most one of the residues $q=1,-1$ and no others. Height four forces respectively $W_+,W_-$ up to input signs by [the exact finite enumeration](campaign60_renewmotion.md#a-very-narrow-angular-margin). Even allowing unrestricted real vectors, replace an ineffective probe by either sign when testing necessity. For **each** admissible path, considering the same failure on the two histories forces

$$
 \{q_j+a_j\bmod 5\}=\{q_j-a_j\bmod5\}=\mathbb Z/5 .
$$

This necessary condition is cheap to exhaust. Reverse all intended increments or all marks independently to quotient two symmetries. Fix the first mark positive. For each of the at most $3^7$ step sequences, take the bit sets representing each choice of each mark on the remaining positions. At each midpoint join all sets that hit it. Intersect these unions over every midpoint, both parities, the sound path and every single failure. There are zero assignments at lengths five, six and seven. At eight there are exactly four normalized step words. None has a pause. **Each has exactly one mark word.** Thus no reading can be ineffective at eight. If one were, assigning each possible mark to that position would give two different solutions even up to global reversal.

For sufficiency at eight use seven intended increments $-1$ and $W_+,W_-$ repeated four times. Compare every pair of original matrices and every independent pair of failure dates. The exact check uses strict separation greater than twice tolerance after normalization, or inequality of residues for a modular client. It also checks the real trials with alternating sign. The old five repetitions of $W_+$ on that path fail on sixteen opposite-sign pairs on the first real client.

## Why an extra prefix is compulsory

At order six take $(10000t,p)=(11,61)$, using root $x=8$ of $x^2=3$. The same coincidences hold at $(31,59)$ with $x=11$. If the first step is $-1$, compare origins $h_1,h_2$. For step $+1$ compare $h_4,h_5$. Select the common sign negative for first probe $W_+$, positive for $W_-$. The first two matrices differ but each indicated scalar agrees modulo $p$. Execute the first step from the lower subscript and fail it from the higher. Both histories now occupy the **same chamber**. No common continuation can recover which matrix was present initially. The receipt contains all eight controlled collisions. Together with the mark uniqueness, these prove the lower bound nine for common height-four full-matrix plans.

Prefix the eight-reading schedule with $V$, still taking every intended step $-1$. The prefix separates each of these collisions and the full comparison verifies every other history. This reverses the role of the two observers. The real angular obstruction first forces the only admissible probes. The modular merge then forces a different probe **before** the first step.

On the [installed-product price](campaign60_broken.md), anonymous measurement of the order-six sign at 11 therefore needs three fixed moving readings to make the lower known-sign price available in the presence of a silent failure. Staying in place cannot grant that saving. At five the information still costs eight or three under motion even though it has zero marginal product value at these rates. The next comparison is feedback on the actual generator commands. A policy that reaches a modular merge cannot repair it later. The four normalized plans give a finite control against which to test any proposed saving. The argument does not assign adaptive prices, allow uncharged extra steps, or send an unknown alternating sign through the modular full-matrix comparison.
