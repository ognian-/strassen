# Closure using just the edge layers

[Design](fiftyseven/shared.md) · [Two counterexamples](lvii_pilot/boundary.md#the-first-failure-on-the-old-five-vertex-board) · [Programs](fiftyseven/carried.py) · [Exact data](../artifacts/campaign57/carried.json) · [Tests](../test_composition57_carried.py) · [What to install](campaign57_fixedstars.md)

Keep the ten first-return layers $E_{pa}$ for the edges of the complete graph on $2,3,5,7,11$ and the identity layer. A point on edge $pa$ has two independently chosen **nonzero** components at $p$ and $a$. A measurement keeps two supplied points fixed. Other point variables are private, with prescribed layers. A gate $x+y=z$ has three distinct incident variables. Copies and repeated occurrences are paid. We ask for feasibility or, in the lower bounds, even the number of completions. A complete selected support closes when the sum of all its points is zero.

**Two independent cycles in the largest comparison are still necessary and sufficient on the edge-only board.** Restoring just one intermediate layer can, however, save a gate without changing the cycle price.

## Carrying a component without projecting it

For $x\in E_{pa}$ and an odd companion $r\ne p,a$ prescribe $u\in E_{ar}$ and $X\in E_{pr}$ with $x+u=X$. This forces $X_p=x_p$ and allows every nonzero $X_r$, exactly once. Indeed $u_a=-x_a$ and $u_r=X_r$. On starting in $E_{pr}$ keep the input. Apply this to a second point $y\in E_{pb}$, $a\ne b$. At least one of the two companions is now free. No permanent external point or layer $E_p$ has been assumed.

For a signed ratio test $y_p=\pm kx_p$, first choose $r$ avoiding the factors of every intermediate and final multiplier. For $k=2,4$ take any odd companion different from $p$. For $k=3$ also avoid 3. Use a fresh zero and an equality gate for every doubling. Build $kX$, retaining the layer $E_{pr}$, then compare with $Y$ by equality through a zero or opposition. The companion equation has a solution exactly when the primary one holds, by choosing the free component. For multiplier one a single gate asking that $y\mp x$ land on $E_{ab}$ suffices. The construction spends respectively $0,1,2,2$ cycles for $k=1,2,3,4$. A transport or final comparison joins trees and introduces no loop. Each reuse in the addition chain creates one.

Allowing exchange of the inputs gives all unit ratios at the odd labels through eleven. In particular at eleven both signs of the inverse of two give the two remaining ratios of magnitude five. At two all nonzero components agree. Thus every set of incident edges can be tested for local closure by scaling one component to one. The local decisions together give closure. The checker ran 132 separate comparison types on 82,336 actual ordered point pairs, with full primary and companion components. The maximum here is six gates. There is no assumption of simultaneous solution across the private interiors of different tests.

The [old second-loop obstruction](lvii_pilot/boundary.md#two-cycles-per-pair-are-necessary-and-sufficient-on-the-full-comparison) holds even on the full grid with every auxiliary layer and all one-cycle counts. Hence its lower bound survives restriction. On an individual tuple two marks suffice for a graph of arbitrary size with these vertex labels, given access to the ten comparison layers. This says nothing about the arity needed on averaged populations.

## Sharp gate counts on the two witnesses

The two rightmost prices are minimum numbers of gates to distinguish the two **given** records by separate pair tests. Peak cycles count independent cycles of the variable-gate graph, including equality wires. A newly admitted layer may be used on multiple variables.

| Layers in input order | Clock | Sums in address units | Peak cycles required | Edge-only gates | One extra layer | Gates with it |
|---|---:|---|---:|---:|---:|---:|
| 15,10,35,6,21 | 210 | 0 and 168 | 1 | 3 | 105 | 2 |
| 33,22,77,6,21 | 462 | 0 and 84 | 2 | 4 | 231 | 3 |

In each case use the third point $x$ and the first $y$. Take $m=2,3$ respectively. Test whether $mx-y$ lies in $E_{21}$. The first case holds on the first record only. The second holds on the second only. Copy $x$ once by equality, double and optionally add the original once more, then require $y+z=mx$ with $z\in E_{21}$. All intermediate multiples keep the edge layer. These are the three- and four-gate witnesses. The status of every named slot and the forced values on failed instances are in the data.

With the extra layer instead take $z\in E_{21}$, form $x'=x+z$ and require $x+x'=y$ in the first case. In the second form $x+x'=x''$ and require $x+x''=y$. The forced $z=y-mx$ is on the required layer exactly at the claimed success. All the primed slots then lie on the one extra layer. The same cycle counts are attained with one fewer gate.

## Why shorter diagrams fail

Only one component with both pins can help. The others have counts invariant under independent unit changes or are constant. If this component has $g$ gates and $n$ variables it has $2g+1-n$ cycles. The tree and one-cycle obstructions require respectively $b=1,2$ cycles, so $3\le n\le2g+1-b$. Even with arbitrary layers, one gate cannot separate the first case. Two gates for the second force $n=3$. Two equations on the same three variables are either identical, or comparing two choices of output forces twice one variable to be zero. At eleven this can give only equality, opposition, an impossible condition or a free relation. All agree on the two records. Conditions at other primes are unchanged. This proves the lower bounds with an extra layer.

For the edge-only lower bounds the checker allows an enlargement of all legal assignments. Only ratios at five or eleven change. At the changed prime, each slot is either zero or nonzero. A gate with one live slot is impossible. A gate with three live slots forces their **edge layers** to agree. Each has one companion prime, and a companion occurring only once cannot cancel. Therefore all three companions are equal. Propagate these mandatory layer equalities and reject any that identify the two different marked layers. Ignore every other compatibility constraint on the hidden layers.

Enumerate every multiset of signed gates with one of its three outputs named, up to three gates and the variable bounds above. Include even disconnected enlargements. For each admitted zero pattern count all solutions on the changed primary coordinate with the first pin normalized to one. For the first example the two changing ordered ratios are both $3$ versus $2$. For the second they are $3$ versus $8$ and $7$ versus $4$. For two gates at five, 69 pattern and equation combinations survive the relaxation. At eleven the two- and three-gate counts are $6,10,306,6534$ for $(g,n)=(2,3),(3,3),(3,4),(3,5)$. Every count agrees. For a fixed genuine layer prescription the remaining primary counts multiply independently and are unchanged, proving the conclusion for all the allowed labels. This also excludes an adaptive menu of such smaller comparisons.
