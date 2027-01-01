# LXI · When can the decoder forget the calibration?

[Forecast](sixtyone/fibres.md) · [Calculations](sixtyone/fibres.py) · [Histograms and witnesses](../artifacts/campaign61/fibres.json) · [Checks](../test_composition61_fibres.py) · [Progressive disclosure](campaign61_fibres_dates.md)

**Two hidden linear calibrations.** If the missing data can be recovered at all, one affine map suffices. **Three.** One missing value already forces a distinction. An unrestricted decoder needs no calibration message, any two calibrations have a single affine decoder, and all three together require two affine decoders. This occurs on a two-reading projection of the 132 Catalan positions and again on the twenty triple coordinates. It can be installed before the seam in the ordered digit experiment is even chosen.

The subject is a vector of arbitrary data on a fixed list of addresses. The law is a table of check columns, the observation is the visible part and their **total** weighted by all the data. A message can depend on the law alone. These are new receiver experiments on old tables. Rewiring a checksum is an explicit additional operation. No claim follows that the rewired settings are available for purchase as Catalan matchings, physical turns or readouts of Jones equation 11.

## The exact obstruction

Use $R=\mathbb Z/p^e$ or any finite product of these rings. Write $T$ for the erased addresses, $J$ for their coordinate inclusion. Under law $P$ see $x$ outside $T$ and $Px$. Data $x$ under $P$ and $x+Jd$ under $Q$ have identical observations just when
\[
                        QJd=(P-Q)x .
\]
Thus arbitrary recovery for the whole family is exactly pairwise recovery, including each law against itself. For each pair require $QJ$ injective and its image disjoint from $\operatorname{im}(P-Q)$ except for zero.

Fix a base $Q$. For one affine decoder replace the pairwise nuisance space by
\[
                        W=\sum_P\operatorname{im}(P-Q).
\]
Its linear part on the checks must kill $W$ and invert $QJ$. The constant part vanishes by testing zero. Conversely such a linear part works after subtracting the base contribution of the visible coordinates. Disjointness and injectivity suffice. On the direct sum define the desired inverse with kernel $W$, then extend to the ambient free module. Indeed in Smith coordinates the value at $p^j e_i$ is killed by $p^{e-j}$, hence divisible by $p^j$ in every component of the output. Choose a preimage on $e_i$. Apply this separately in each factor. For two laws there is only one nuisance image, which proves the first assertion. This argument uses unrestricted input data and genuine module-linear readout.

## Changing one prime at a time

Use the first $k$ entries at each address of the [primitive dual](sixty/planar_receiver.py) on the first 132 purchased positions of the six-pair experiment. For the twenty triples of six letters use the transposed list of the five noncrossing chord contrasts. A diagram contributes zero unless the triple selects one endpoint of every chord, and otherwise $(-1)^{\#\text{ right endpoints selected}}$. Summing over triples containing a fixed pair cancels on the free chord or vanishes. For the [ordered turns](campaign60_instruments_turns.md) take every triple of two-element subsets of four rounds. Record the three consecutive counts $2-|A\cap B|$ with last comparison across the specified permutation. A four-cycle is the single-tour case. A three-cycle with a fixed round is a changed seam. Both orderings use all 216 records with their addresses intact.

Project each list modulo six. At the selected prime interchange just the two columns at $i,j$ and leave the other prime unchanged. Each entire primary histogram survives. For this test erase **one other** position $\ell$, requiring its column nonzero in both fields so either disclosed table solves the problem. The nuisance is spanned by $v_i-v_j$ at the changed prime. Failure means $v_\ell$ is a nonzero multiple of this difference there. This is a prediction about the first loss without any decoder fitting. Give position $i$ the unit of just the changed component. A suitable change at $\ell$ makes the two readings identical. The archived tuples give $i,j,\ell$ and the coefficient of the difference in $v_\ell$. Even the paired histogram survives if the untouched primary columns coincide.

Here the entries count swaps, once for each unordered pair of addresses. The first count is how many changed, the next is how many hide at least one failure, the last counts such failures **among swaps preserving even the joint histogram**, with that population in the denominator.

| Positions and features | Binary change | Ternary change |
|---|---|---|
| 132, four | 8141, 8141, 105/105 | 8536, 8520, 500/500 |
| 132, five | 8415, 8415, 39/39 | 8606, 5487, 141/230 |
| 20, four | 180, 108, 0/0 | 189, 72, 0/9 |
| 20, five | 180, 0, 0/0 | 190, 0, 0/10 |
| 216, open pair | 16128, 16128, 0/0 | 17496, 17496, 1368/1368 |
| 216, four-cycle | 19328, 19328, 0/0 | 20408, 20408, 1080/1080 |
| 216, fixed round | 19008, 19008, 0/0 | 20088, 20088, 1080/1080 |
| 12, Jones square | 36, 36, 12/12 | 48, 32, 16/24 |
| 12, Jones cube | 36, 36, 12/12 | 48, 48, 24/24 |

A denominator zero means the swap population is empty. The [return experiment](sixtyone/fibres_seam.py) records the [other losses and controls](../artifacts/campaign61/fibres_seam.json). For Jones take the **marked coordinates** $(y,s)$ with $s=y^m$, $y=hw=i/D$, $1\le i\le12$, $D\equiv1\bmod6$ sufficiently large. Use positive $h=w=\sqrt y$ and a fixed small positive $t$. The table is their reduction modulo six. The [physical gain experiment](campaign61_contact.md) asks what can be seen with only the sum.

Two surprises concern the direction of the transfer.

* On the twenty positions the fifth reading **removes every single outside failure**. Yet every changed binary swap fails on some pair and 180 ternary swaps first fail on pairs. For the ten ternary changes preserving the joint histogram the minimum is **three**. These last changes exchange exactly complementary triples with opposite columns. Two other complementary addresses are unavailable for this one direction. For a noncomplementary swap, erasing the respective complements already supplies the two independent columns. For a complementary swap the algorithm searches all smaller erasures, requiring independence at both primes and testing the difference against their span. For instance positions 3 and 16 require 0, 1, 2 with coefficients $1,1,1$ at three. The outside restriction is important. Erasing a swapped endpoint itself can leave an unknown sign after just one loss.
* On the digit turns, recording an actual closing count changes the two primary swap populations. The open pair is completely insensitive to the seam. Now hide **which seam was used**, without artificial swaps. The third counts agree on 120 addresses and differ by one on the other 96. Address zero has identical column $(0,0,1)$ at both seams. Losing that very address prevents recovery at **both** primes since even one differing visible address generates its column as nuisance. Knowing the law restores it immediately. Equality on the victim is no guarantee of safety.

## Curvature permits recovery and forbids a common affine map

At 132 take the first two features. They contain every point of the ternary plane. At twenty only seven occur. Replace the second by the second minus the third and the complete plane appears. The two open turn counts already have it on both seams. Choose one occurrence of each grid point, keeping a further address $i$ with ternary column $(0,1)$ and nonzero binary column. The archived grids are in lexicographic order, with outside targets $3,3,1,1$ respectively using indices from zero. Permute the nine ternary columns by translation by $(a,a^2)$ for $a=0,1,2$ and hold every binary column fixed. Each nonidentity translation moves all nine. In these examples the paired histogram changes.

After erasing $i$, subtract visible contributions at the base law. The ternary checks now give
\[
             (ua,\ x_i+ua^2),\qquad u=\sum_{\mathrm{grid}} x_j.
\]
At two the same column always recovers the answer. At three, $u$ and $ua$ determine $ua^2$ even at $u=0$. Yet any common affine map requires $a^2=ma+b$ on the announced class. To see necessity set one visible grid position to one and all other visible positions to zero, then vary $x_i$ freely. Sufficiency uses the correction $mua+bu$. Every two points fit, all three fail. One erased position and three calibrations are both minimal. This is a geometric source of [whole-intersection failure](campaign60_lag.md), with an actual unrestricted decoder surviving the failure.

The same argument works on an abstract grid modulo $p^e$, translating by $(a,F(a))$ for any integral polynomial $F$. If $u(a-a')=0$ then $u(F(a)-F(a'))=0$ by the polynomial difference identity. This proves unique correction without cancelling a zero divisor. Affine instructions cost exactly the number of nonvertical affine lines needed to cover the graph. The original finite populations are used only where the required grid is present. At higher precision the new experiment has its own full grid. Taking $F=a^m$ transfers the two Jones ties, whose controls can represent every residue at each finite precision by choosing a sufficiently large denominator prime to the modulus. **Reversing the prediction**, the cubic has linear reduction at three, so one affine decoder must suffice there. The square requires two. On the earlier transposition test the cube had *more* failures.


## Exact affine cost of the cubic at three

Let $Q_e$ be the [quadratic price](campaign61_fibres_dates.md) at three, including $Q_0=1$, and $C_e$ the cubic price. Then
\[
  (C_0,C_1,C_2)=(1,1,3),\qquad C_e=2Q_{e-3}+C_{e-3}\quad(e\ge3).
\]
The two sequences start as follows. The checker exhausts all affine lines through precision three, verifies the explicit covering lists on every residue through precision six, and constructs their coefficients through nine.

| Precision | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|
| Square | 2 | 3 | 6 | 9 | 18 | 27 | 54 | 81 | 162 |
| Cube | 1 | 3 | 3 | 5 | 9 | 15 | 23 | 45 | 69 |

At precision two a line confined to one residue class covers at most three points and a crossing line has unit slope, hence at most one point per class since the cubic derivative vanishes modulo three. Constants on the three classes attain the price.

For $e\ge3$, in branch $a=r+3z$, $r=0,1,2$,
\[
                 a^3=r^3+9r^2 z+27(z^3+r z^2).
\]
Thus one can use the three smaller problems for $F_r=z^3+r z^2$ at depth $l=e-3$. Conversely a line working only in this branch projects to a subset of a single line's roots in the smaller problem. If the reduced slope after subtracting the first two terms and dividing by 27 is integral, use that line, whose intercept is integral whenever there is a hit. Otherwise comparing any two hits forces the same $z\bmod 3^l$, by taking valuations of their difference. An original line crossing branches has unit slope and at most three hits in total. After projecting the single-branch lines, each missing reduced point costs **nine** original hits. One extra reduced line per missing point is therefore affordable out of the crossing lines. Optimal costs add exactly.

It remains to justify the price $Q_l$ on each unit branch. The depths zero and one are immediate since $z^3=z\bmod3$. For $l\ge2$ write $k=\lfloor l/2\rfloor$, $t=3^k$. Use parents of depth $k$. A tangent through one representative covers its parent for even $l$. A secant through representatives of two children covers both for odd $l$, with a tangent for the unpaired child. Indeed the residual factors as $(z-a)(z-b)(z+r+a+b)$ with $a,b$ the representatives, using $a=b$ for a tangent.

Here the third factor needs a lower-bound argument. Modulo three a line has at most two distinct hits, since $z^3=z$ there as a function. If all hits are simple there are at most two lifts in total. If there is a lifted root $a$ above a double root, the polynomial factors over the ring as
\[
                    (z-a)(z-b)(z-c),\qquad c=-r-a-b,
\]
with $b\equiv a\bmod3$ and $c$ in a different residue. Indeed the quadratic quotient has two distinct simple roots modulo three. Each simple root lifts uniquely, one digit at a time by its unit derivative. There is no triple root since $r$ is a unit. If the double root has no lift the simple part alone contributes at most one hit.

If $a,b$ lie in a common parent $i$, assign the line to $i$. It covers at most $t$ points there for even $l$ and $2t$ for odd $l$, by the quadratic calculation within the branch. Its only possible outside hit lies in parent $-r-2i\bmod t$, a **permutation** of the parents. Otherwise $s=v_3(a-b)<k$ and the line covers at most $2\cdot3^s+1\le 2t/3+1$ points altogether. Call these latter and unassigned simple lines external. For even $l$ the per-line maximum is $t+1$ and $\lceil t^2/(t+1)\rceil=t$, as required.

For odd $l$ let $j_i$ be the assigned counts and put $D=\sum_i(2-j_i)_+$, $B=\sum_i(j_i-2)_+$. The deficient parents need at least $tD$ points beyond their own lines. The permutation rule supplies at most $2D+B$ of these from lines assigned elsewhere. If $k\ge2$ then $t-2\ge 2t/3+1$, so at least $D-B$ external lines are needed whenever this quantity is positive. For $k=1$ the same conclusion follows by assigning **all** lines. Two distinct mod-three hits force one to be double, and a single hit can be assigned to itself. This respects the same capacity and permutation bounds with no external lines, giving $3D\le2D+B$. Thus every odd case costs at least $2t$, proving the recurrence.

The cubic price records the different geometry of its unit and zero branches. A visual lack of curvature at the first prime digit does not identify which subsequent precision will be expensive. Which other marked polynomial families admit an exact recursion closed under such branch changes?
