# Three erased intervals and one retained date

[Forecast](campaign64_choicesforecast.md) · [Two erasures and pooled tariffs](campaign63_choicesdouble.md) · [Generator](sixtyfour/choicestriple.py) · [Full archive](../artifacts/campaign64/choicestriple.json)

## Three double contacts on a Laurent section

Number $d\ge6$ gaps from zero. Multiply the [same section](campaign61_choicescurrent.md) by $s_I^2s_J^2s_K^2$ for three disjoint nonsingleton intervals chosen **after** installing a flag. Keep the whole resulting Laurent expansion. Set $k=\lfloor(d+1)/3\rfloor$. The exact minimum length for recovering the ordered tree, even for nonlinear flags, is
\[
                            1+\lceil\log_2 k\rceil .
\]

As before, the reduced denominator identifies the three missing factors and local division recovers every other interval's winner. Proper subinterval winners leave at most the two endpoints in dispute. Adjacent erased intervals cannot both change since the observed winner on their union determines one. Extend $[i,j]$ on the right to $[i,j+1]$ and label it by the first of $2,5,\ldots,3k-1$ that it contains. This exists because the extension contains at least three consecutive positions. Number the labels from **zero**, prepend a one and XOR those intervals with their left endpoint winning. Any difference between completions toggles at most three labels. Changed intervals have disjoint extensions, so two give a nonzero XOR, and one or three have odd parity. This recovers every lost winner. Appending a parity bit to the old nonzero labels wastes one bit precisely at powers of two.

For the converse, take $k$ disjoint pairs separated by higher gaps. Flip the pairs independently, changing only those pair winners. For $k\ge3$ take the radius-one balls about both endpoints of any cube edge. Their union has $2k$ vertices and diameter three. Every two can be confused by erasing the differing pairs and padding to three among the other pairs. For $k=2$, at six and seven gaps take $[0,1],[4,5]$, with the high middle pair $[2,3]$ a third contact. This gives the four required vertices. Extra gaps can be made taller and kept fixed.

The archive enumerates every order, including all interleavings. Counts are summed over positions of the three contacts.

| Gaps | Triples of contacts | Two-tree replies | Four-tree replies | Eight-tree replies | Orders in eight-tree replies |
|---:|---:|---:|---:|---:|---:|
| 6 | 1 | 34 | 2 | 0 | 0 |
| 7 | 7 | 642 | 39 | 0 | 0 |
| 8 | 28 | 7460 | 418 | 2 | 2016 |

For three fixed separated intervals of lengths $r_i$, the last ambiguity count in trees grouped into octets is $C_{d-\sum r_i}\prod C_{r_i-2}$. The interior trees and the outside tree after excision determine it. Endpoints must beat all interior points but lose to each immediate outside neighbor for both orientations to be possible. They can be inserted at such heights simultaneously and no crossing interval can then change. With adjacency there are no octets. If only the first AB/BC activation is required, the first pair above forces one bit and its order suffices. The two supplier nodes and physical trace still charge **524** with that bit and **536** if the first supplier is already fixed.

## The exact copy tariff with one surviving date class

Keep the [quoted 506 spans and all 34 marked 538 returns](campaign62_choicesrelay.md). The four dates, counted from zero, report $a,a,b,b$ on 506. Price asks for $a\lor b$, audit asks for $(a,b)$. Positive 538 returns report 0101 or 1101, negative ones 1010 or 1011. Name one date in advance and mark **all** its copies. Only this membership bit survives for every arrival. The copies of each other date share a single pool. Use every date at least once with a fixed polarity on each individual copy. A tag itself cannot be changed by a payload error.

Let $k=f+2e+1\ge2$ for up to $f$ withdrawals and $e$ wrong payloads. The minimum common sizes are the same for price and audit in the two tagged rows.

| Service | $k=2$ | $k\ge3$ |
|---|---:|---:|
| Ordered, first two instructions together | 4 | $2k$ |
| Tagged, first two together | 5 | $2k$ |
| Tagged, first instruction alone before committing to $a$ | 6 | $2k+1$ |
| Pooled, price and sign, first two together | 6 | $2k+2$ |
| Pooled, audit and sign, first two together | 6 | $3k$ |

For the two pools the distance is the **sum** of the absolute weight differences. Align equal bits within each pool. The remaining mismatches can be hidden exactly when their number is at most $f+2e$ by deleting up to $f$ mismatches and splitting the others between two error budgets. Conversely, equal received weights permit an alignment of the survivors, and matching erased positions arbitrarily in each pool adds at most $f$ mismatches. This uses the publicly known original class sizes. Distinguishing 00 from 10 and 01 forces at least $k$ copies in each half, even with ordered reports. If $a$ must be decided after date zero alone, pay $k$ then and at least one more on date one.

For $k\ge3$ use **all positive** copies. With the first two instructions available together use counts $(1,k-1,k-1,1)$ and tag date one. A change of $b$ alone costs distance $k$. A change of $a$ costs $k-1$ tagged and at least one in the other pool even if $b$ changes. Opposite signs on 538 differ by $k-1$ tagged and the untagged difference has magnitude at least $k-2$. The first two reports alone separate $a$ in time with distance $k$. For an earlier commitment take $(k,1,k-1,1)$ and tag **date two**. On 506 a change of $b$ costs $k-1$ tagged and at least one untagged. Changing $a$ alone costs $k+1$. On 538 the tagged difference is $k-1$ and the residual is $1+\epsilon-k\delta$ with $\epsilon,\delta\in\{0,1\}$, never zero. Ordered reception also meets $2k$ with the first construction, including $k=2$.

At $k=2$ use $(1,2,1,1)$ tagged at one, as before. For early commitment use signed counts $(2,-2,1,1)$ tagged at zero. The first pair suffices for $a$ before the second instruction and all final distances are at least two. The archive excludes every tag and polarity at four copies, and at five with two isolated first reports. Those first two must agree in polarity or one withdrawal already defeats the first commitment. Two copies of opposite polarity that cancel have therefore not been omitted from any viable case. The untagged bounds are the [previous weight inequalities](campaign63_choicesdouble.md).

This reverses a prediction from the tree. There the three missing **positions** are inferable and one parity extension suffices after renumbering. Here no recovery of the individual lost positions is needed. A single tagged class pays for every larger error budget as cheaply as the entire time order. Requiring an earlier decision changes which class should be retained, and raises the minimum even when the final audit is unchanged.
