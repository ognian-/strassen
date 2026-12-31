# How much does one joint payment cost?

[Forecast](fiftynine/participants.md#time-limits-on-physical-returns) · [Dated groups](campaign59_dates.md) · [Verifier](fiftynine/repay.py) · [Integer certificates and words](fiftynine/_bill538.json) · [Prices and checks](../artifacts/campaign59/repay.json)

Choose the physical return experiment on word 538. Keep the 130 original actions in order. Insert any number of reversible excursions at slots 30, 44 and 76, **each** of length at most 24. Use the same 630 labels, no exterior result loan and serial aggregate use. Each trip restores the live values, physical loans and fixed date. The signed pair counts $v$ of an individual trip may be nonzero. Across the added trips they must sum to zero. Price only their total number of actions.

Observe the signed count of label 591 at the first slot. Denote the contribution of a trip by $m$, so $m=v_{591}$ there and $m=0$ at the other two. Call its required sum $h$. Every two-slot transfer and every sum of such transfers has $h=0$ by the [integral intersection test](../artifacts/campaign59/dates.json). This measurement sees the single missing rational direction. The all-integer price is

\[
 \boxed{C(h)=2\left\lceil\frac{1021|h|+31\,(|h|\bmod2)}6\right\rceil.}
\]

| $h$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| Extra actions | 0 | 352 | 682 | 1,032 | 1,362 | 1,712 | 2,042 |

The 130 original actions are common. When a client buys one unit, insisting on the particular fundamental walks used to compute the group costs **452** extra actions. Allowing all closed walks of the very same maximum length saves 100. At six units the unrestricted menu even reaches the fractional rate $1021/3$. Algebraic generation of every liability says little about its physical price.

## A proof by three parity measurements

By reversing individual trips take $h\ge0$. Use the integer prices $z$ under `prices` in the [certificate](fiftynine/_bill538.json), zero on omitted labels. For a trip of length $l$ set
\[
 D=3l-z\cdot v-1021m,\qquad p=(v_{586}+m)\bmod2.
\]
Use residues 0 and 1. The first check gives $D\ge18p$. This inequality holds **on trips**. The price on a directed edge may have either sign.

To verify, at each length $0,\ldots,24$ minimize the sum of the directed charges at each physical vertex and parity. Start at the appropriate root with parity zero. Each step adds the edge charge and toggles the indicated parity. No walk returning by step 24 leaves the radius-twelve ball. The three balls have 800, 3,443 and 904 vertices. Every trip has even length by physical loan parity. The [tables](../artifacts/campaign59/repay.json) give the minima at every even length, with null for an impossible parity.

For even $h$ sum the inequalities and round up to even length. For odd $h$ the total defect $3\sum l-1021h$ is odd and $\sum p$ is odd. Suppose the defect were below 31. Then it is at most 29. Exactly one trip has $p=1$. That trip has defect at most 29 and all others have defect at most 11 each.

Only on this last restricted family use $w=(v,p)$, writing 631 for the coordinate of $p$. With the prices $g$ in `cuts`, check
\[
 2D\ \ge\ g\cdot w+8\left(\sum_{i\in F}w_i\bmod 2\right)
                    +18\left(\sum_{i\in G}w_i\bmod 2\right),
\]
\[
 F=\{283,293,297,424,631\},\quad
 G=\{204,294,296,431,432,589,592,631\}.
\]
Here each parenthesis means the parity of the entire sum. Both parity bills add up to at least one occurrence because all original label balances vanish and $\sum p=1$. The linear part sums to $g_{631}=36$. Thus $2\sum D\ge36+8+18=62$, a contradiction. This proves the claimed lower bound including its odd surcharge. Extending this second inequality to arbitrary trips is unnecessary.

To check the restricted list, first compute backward minimum charges for at most $t$ remaining steps and each terminal parity, $0\le t\le24$. A reversed edge with forward charge $c$ costs $6-c$. Then enumerate prefixes by length, vertex and **full** signed count, discarding one only when both completion budgets fail by the backward minima. At fixed length, vertex, slot and count the charge and parity are determined. On returning to the root retain the least defect at each $(v,m)$, merging the results of the three slots. Empty balances automatically pass. There are 484 other signatures, 230 of zero defect. The inequality is tight on 153 even and two odd signatures. Each can be checked by direct integer substitution.

## Attainment and the equality case

`batch` lists physical words for the six positive residues, including six itself. Each entry gives multiplicity, slot and signed edge sequence. The verifier follows the graph and also executes every modified program on the original live values with the [independent calendar](fiftyfour/_signed.py). Peak debt is three. Concatenation at each slot preserves the final payment and $C(h+6)=C(h)+2042$ for $h\ge0$. Inverses supply all negative demands.

Even among the 230 zero-defect signatures, only **44** occur in some balanced equality. To verify, the linear form in `combo` is nonpositive on all 230 and vanishes on exactly 44. Every balanced equality must make every summand zero. The positive integer multiplicities in the same record, ordered lexicographically by the sparse signature and $m$, jointly balance all 44 at $h=12$ in 182 trips. This proves sufficiency too.

For the fundamental-walk control take the actual short list in [moves](../artifacts/campaign59/loops.json), allowing inverses. The separate prices $y$ under `trees` give $|y\cdot v+452m|\le l$ on each such generator. The word in `tree` attains 452 at one. Thus even a complete integral description with exact deadlines can lose a large amount of cost information when used as a list of purchases.

## Reverse tests and search record

With no length cap the original three slots lose the joint obstruction. Replacing the third by slot 118 gives a different surviving observation, label 223 there. With either middle slot, 44 or 76, the result on 223 can be one even though it vanishes on every pair transfer across **all seven** anchors. The two `three` entries execute in 260 and 258 extra actions respectively. These are witnesses only.

The prices were found by first optimizing over fundamental walks and then adding cheaper trips from the finite length recursion. A trial using only linear charges gave the rate and missed the integral correction. A direct branching attempt on the cheap signatures was stopped after hundreds of branches. An exploratory projection onto fewer coordinates lost parity information. Correcting a fractional-coordinate indexing error and retaining two residues led to a ten-leaf alternative check. The final proof uses only the three explicit parity measurements and the original physical counts. It needs no assumption of solver optimality. The result is specific to the deadline and legal insertions here. It places no additional lower bound on the shortest program for the underlying word.
