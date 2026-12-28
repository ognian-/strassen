# LVI · An actual Hasse branch loses its common witness at a zero

[Six rows and their signed body](campaign56_momentfaces.md) · [Initial 17 tests](campaign56_coupledrows.md) · [Exact verifier](fiftysix/facetreset.py) · [Primal and dual certificates](../artifacts/campaign56/facetreset.json) · [Independent replay](../test_composition56_facetreset.py)

**On one actual surviving branch, every proper projection admits a bounded real completion while the full six rows have no common completion.** The first loss of a common real completion occurs when the next signed digit is fixed at zero. The six coordinates here are the four Hasse moments of orders $3,9,26,89$ and the even and odd counts.

Use the leading difference $+1$ at 223. The next fourteen signed differences in descending order are

~~~text
---++-+-0++-0-
~~~

Write $B_i$ for the sum of those fixed signed columns down to $i+1$. The vertices yet to be visited in this search lie at positions 1 through $i$. For a selection of rows $R$ measure the largest $t$ such that
$$
     \sum_{j=1}^i x_j V_{j,R}=t B_{i,R},
      \qquad -1\le x_j\le1.
$$
Here $V_j$ is the six-entry column. The sign of $B_i$ is immaterial by symmetry. A value at least one is necessary for binary words to collide. The resulting bounded **real** solution is exact as a convex feasibility certificate. It need not be a signed digit sequence.

The LV moment shifts keep the displayed branch through $i=208$. The new test gives these exact optima, shown rounded below.

| Rows at $i=208$ | Largest $t$ |
|---|---:|
| All six | 0.997352 |
| Omit order 3 | 1.077153 |
| Omit order 9 | 1.337561 |
| Omit order 26 | 5.918318 |
| Omit order 89 | 1.738795 |
| Omit even count | 1.001675 |
| Omit odd count | 1.000739 |

Consequently no linear inequality in five or fewer of these coordinates could have made this exclusion. The choice of coordinates matters. The total count $F(1)$ already suffices with the four moments. This different five-row test uses **both** even and odd entries. The alternating count is not needed for this particular rejection.

## The exact time of failure

At $i=210$ there is a feasible common real lift, with optimum strictly above one. Next fix the digit at 210 to zero. This removes one available segment without changing the demand. Now the full optimum is strictly below one. These two claims are checked by the same certificates as the table. At any earlier cut one can restore the intervening fixed digits with their opposite signs to continue a solution at unit scale. Likewise every five-row lift in the table gives a lift at the preceding cut $i=209$. Thus all the proper projections are feasible even at the first failure. The archive stores $B_{208}$ and every rational scale and certificate for the table and these two cuts.

## Two sides of each certificate

Pick $d-1$ column positions $J$ when $d$ rows are retained. The positions in the archive were suggested by linear programming. The proof uses integer arithmetic throughout. Compute the signed maximal minors $h$ annihilating the selected columns, choosing the sign with $h^\top B>0$. Every bounded completion obeys
$$
 t\le \frac{\sum_j |h^\top V_j|}{h^\top B}.
$$
For equality assign each position outside $J$ the sign of its reading under $h$, breaking a zero tie by $-1$. Solve for the $d-1$ unassigned coefficients and $t$ by Cramer's rule with columns $(V_J,-B)$. Check that all coefficients are bounded by one and the displayed upper bound holds at equality. A certificate [row dropped, positions, denominator, numerators] lists those free coefficients in position order, then $t$. Minus one in the first field keeps all rows.

At the failed full cut $i=208$ the five positions are $59,62,149,192,207$. At $i=209$ the same positions work. At $i=210$ they are $59,62,151,193,208$. This obstruction to treating separate possible completions as interchangeable can arise before a later integer check ever runs.

## Turning exclusions back into a new reading

The original 17 normals gain 51 exclusions under both counts. Does any of this particular gain require the count information? Return each of those 51 actual branches to the **four** real moment rows. Supporting directions from that search suggested annihilating the three positions $i-60,i-16,i-1$. Test this one direction on the same fourteen-step cuts. It rejects **all 51** without any count condition. The program checks this at the level of individual branches. The unconditioned survivor totals are now 383, 388, 426, 467, 501 at highest indices 220 through 224. Conditioning the new direction on both counts removes 3, 1, 3, 5, 0 more, respectively. The branch proved above is among these twelve. Its moment-only feasibility now rules out any four-row replacement.

For the total-only check on that branch let $f$ be this new signed cofactor functional on the four moments in increasing order. The high suffix has counts $1,-2$. To bound $-f(B)$ use required count one on the remaining 208 positions. Start with all signs negative and add the largest 209 entries of the doubled weight list. The archive gives that maximum and the strictly larger reading $-f(B)$. Without the count, the sum of absolute contributions would allow the reading.

The new offsets were fitted to these examples. They carry no prospective prediction of the gain elsewhere. This result concerns a branch within the five previously excluded leading indices. It does not change the open interval $225\le N_4\le623$.
