# Jones installations under three and four losses

[Forecast](campaign63_forecasts.md) · [Earlier stocks](campaign62_jones.md) · [Odd relations at 78](campaign62_retire.md) · [Physical alphabet](sixtytwo/retire.py) · [Signed installations](sixtyone/triples.py)

Keep 70 unknown coefficients, no known total and an integral linear inverse after every disclosed loss. The physical alphabet has 70 dimension settings $O$ and 840 role settings $J$. Their values at a four-set $t$ are
$$
 O_A(t)=1+\binom{|A\cap t|}{2}+[A=t], \qquad
 J_{abcd}(t)=[a\in t]\,[b\in t\text{ or }\{c,d\}\subseteq t].
$$
The underlying support of either is the four-set of labels, independent of order. An obstruction modulo one prime on any allowed lost set rules out an integer decoder.

## A third price at four losses

For the **actual ADVANCED 81** of LXI the price is now **86–88**. The [seven extra readings](campaign62_jones.md#four-losses-with-the-same-physical-prices) still give the upper bound. The lower bound charges only the binary part of the task. This also raises the bound when replacements are allowed to repeat an old setting.

For a physical matrix $A$ take checks $H$ whose rows are a basis of all relations on its rows. Recovery despite loss on $L$ requires and over a field is equivalent to independent columns $H_L$. Indeed the possible output differences are exactly the kernel of $H$. Adding rows $r_i$ adds checks $(r_iL_0,-e_i)$ for any fixed left inverse $L_0$ of $A$.

Group all unordered pairs of old addresses by the sum of their binary check columns. Each group consists of disjoint pairs, and their new bits must be distinct. The largest group has eleven pairs, requiring at least four bits. Suppose four suffice. For **any two** of the new settings, inside **every** old group each possible two-bit word can occur at most four times. Otherwise no further two bits suffice. Check this on all 413,595 pairs of distinct physical settings. The numbers left after all groups down to each size are

| Group size | 11 | 10 | 9 | 8 | 7 | 6 | 5 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Pairs left | 104055 | 36051 | 3386 | 106 | 8 | 4 | 4 |

They are `O0134/2645`, `O0134/7206`, `O0157/2306` and `2356/7425`. Four distinct new settings would require **six** such pairs. Repetition only gives three independent bits at best, already too few for eleven.

The [reconstruction](sixtythree/survive.py) and [certificate](../artifacts/campaign63/survive.json) also recover 2,129, 87 and 3 deficient four-sets at 2, 3 and 5. Group the projective sums $h_i+k h_j$ with nonzero $k$. Each match of two disjoint pairs gives a dependence with the recorded normalizers. Retain the split into first two and last two addresses to avoid triple counting. The minimum number of settings repairing a single one of the resulting 2,219 obligations is 340, yet no four jointly work. A cover of the obstructions suffices on this installation using the [earlier integral check](sixtytwo/four.cpp), because any loss of a new address leaves at most three old losses. Five and six additions remain open.

## Eight-term parity trades at 80

Keep either original signed 72. Choose eight distinct supplements with even multiplicity on each underlying support. Require their binary sum to vanish. This broadens the previous test to *every* grouping of $O,J$ on these supports, including repeated supports and no $O$ at all. It is still a restricted family. A binary relation on the supplements need not have this shape, and a general successful installation need not supply that relation.

The [producer](sixtythree/trades.py) and [join](sixtythree/trades.cpp) form all $70\binom{13}2=5460$ same-support pairs. Form all unordered disjoint pair pairs, sorted by their full 70-bit xor. Join equal sums with four pair indices increasing, discarding repeated settings. This covers every allowed trade by grouping on supports. The 14,843,010 half lists yield 3,681,510 decompositions before identifying equivalent eight-sets. Split each of the two old classes by the first seven columns of the new word as in [LXII](campaign62_jones.md). Parity supplies the last bit and forces any separation to have distance at least two within that class. That distance, together with the old trade bit and new unit columns, is precisely binary three-loss protection.

Exactly [13 sets on FIRST and 11 on ADVANCED](../artifacts/campaign63/trades.json) pass, up from two and one. **All 24 fail at three**. The [witnesses](../artifacts/campaign63/integral.json) use zero-based addresses in signed order, followed by the two dimension settings and the listed additions. The [integer check](sixtythree/integral.py) projects out the final old address using its signed unit. Lifting the resulting checks with a zero there and restoring the signed trade generates the full relation lattice, since eliminating that coordinate reduces every relation to one on the shortened installation. The early section is integral, so reduction gives all relations modulo three. The projective span test finds dependent columns directly.

## Retire one original setting

Keep those eight supplements and retire one of the original 72. At 79, three further losses would require protection on every old four-set containing the retirement. In every case at least one such four-set fails modulo two. At 80 try **each** of the 910 replacements except a reissue of the retired name. A new measurement must repair every such four-set. This condition is sufficient over the binary field since losing the replacement leaves only three losses on the unshortened 80.

Of $24\cdot72$ retirements just one offers any binary replacement. On FIRST with `0146 0157 3125 3145 4106 4135 5107 5123` retire old address 47 and buy `4137`. This simultaneously meets 213 obligations. It fails on losing **0, 6, 56** in shortened order modulo three. See the [direct check](sixtythree/fresh.py) and [residue](../artifacts/campaign63/fresh.json). The unrestricted [81 constructions](campaign62_retire.md) remain available. No price claim for arbitrary retirement supplements follows.

## Before choosing roles at a fresh 78

The [full trade theorem](campaign62_retire.md#a-fresh-78-requires-every-address-in-an-odd-relation) forces every purchased row to occur with odd coefficient and forbids any circuit of length below fourteen modulo two. We can now test a proposed support multiset **without assigning a single role**.

* At every vertex $v$ the number of purchased supports containing $v$ must have the parity of the number of $O$ purchases. To see it sum each row over states containing $v$. An $O$ row is odd exactly on intersections of size zero and one, giving 4 such states inside its support and 13 outside. For $J$ the counts in positions $a,b,c,d$ are $19,15,9,9$ and outside the support 6. This excludes every proposal made of 39 mixed $O,J$ pairs on common supports.
* Partition the eight labels into four pairs. Among the purchases, those supports meeting every pair exactly once must number **at least four and even**. Sum over the 16 transversal states. The sum of any Boolean monomial on fewer than four labels is even, by varying a free pair. Both types have leading monomial equal to the indicator of their four-set modulo two. Thus the response is precisely the transversal indicator, giving evenness by the full trade and minimum four by the loss requirement. More strongly the span of all 105 such tests has dimension 14 by elimination. Every nonzero combination must pass the same even-weight and distance test. This takes the cube method back to physical stock selection.
* At least **24** of the 78 settings must be $J$. On the 20-dimensional kernel of all $O$ observations modulo seven, confirmed by the [fixed-installation computation](context/irreducibility_proofs.md#3-what-the-70-fixed-dimension-readings-cost), only $J$ contributes. With three erasures one would need at least 23. At exactly 23 the three independent checks of this restricted code would give 23 projective points in a plane over seven with no three collinear. Through any one point there are eight lines, so there could be at most nine points. Dually at least four $O$ are needed because the constant input is invisible to every $J$ modulo nineteen.

These tests constrain different projections. The small binary trades used for the 80 constructions themselves violate the circuit condition at 78. They cannot simply be transplanted into that search. The fresh interval remains **78–81**.
