# LVI · Repairing a translation chart on the actual ordered spiral

[Plan](campaign56_plan.md) · [LV jump prices](campaign55_turnchart.md) · [Local obstructions](campaign55_distant.md)

## Choice before the patch search

Keep the actual tied ring order on the square spiral, in particular the southeastern wrap. Test whether the two exterior private names can be the **only** extra names on the central patch. Start from the certified LV exterior assignments at jumps 3 and 4, with budgets 27 and 43. Allow reassignment of the central sites and vary the radius of the patch. A stronger control permits shifts after two layers on the distant turn. Compare with the all-jump linear rule and the existing 28- and 45-name bounds. I expect at least one of the two patch repairs to work. A failure at a fixed boundary can exclude only a corresponding assignment and patch radius.

## The strip optima cannot extend, even without symmetry

Both optimal central-strip alphabets fail on the unrestricted distant turn. The obstruction already holds on a slightly wider strip. In particular it excludes a permutation chosen only every second step, a different permutation further along each arm, and arbitrary departures from both conventions.

| Jump | LV central strip | New fractional lower bound | Entire distant turn | Whole ordered spiral | Uniform global comparison |
|---:|---:|---:|---:|---:|---:|
| 3 | 25 | $7028/280=25.1$ | 26–27 | 26–28 | 41 |
| 4 | 39 | $198/5=39.6$ | 40–43 | 40–45 | 61 |

The last three upper bounds in each row use the [LV exterior](campaign55_distant.md) and [ordered gluing constructions](campaign55_turnchart.md). The new lower bounds apply separately on each of the four physical turns including the seam. They do **not** apply to the [radius-12 finite board](campaign55_turnboard.md). In that experiment one jump still lies between 38 and 42, while the [two-jump path](campaign56_stepshift.md) now costs exactly 704.

### An obstruction with the old assignments held fixed

In the ideal northeast turn put $h=\max(x,y)$ and $d=y-x$. The order of later sites is lexicographic in $(h,d)$. The LV central formulas send $h+$ phase modulo the central price on $-r-1\le d\le3r-1$. Merely adding the point $(d,h)=(-5,0)$ at jump three, or $(12,0)$ at jump four, already conflicts with a representative of every name in the corresponding formula. The `pinned` records give those representatives in order and the [independent test](../test_composition56_turnrepair.py) checks the intersections of the exact centre sets. The real question is whether changing the old labels too can remove this obstruction.

### Price after refitting everything

[Checker](fiftysix/turnrepair.py) · [Integer certificates](../artifacts/campaign56/turnrepair.json)

Assign weights by diagonal, increasing $d$ from the indicated starting value.

| $r$ | Diagonals | Independent allowance $c$ per layer | Weights |
|---:|---|---:|---|
| 3 | $-9$ through $11$ | 280 | $56,72,108,180,232,336,241,241,237,228,264,277,840,892,872,784,572,380,156,48,12$ |
| 4 | $-8$ through $14$ | 5 | $2,2,2,3,3,3,3,3,3,3,4,5,15,19,21,23,22,19,16,13,8,4,2$ |

To choose these profiles I optimized against independent periodic traces in the finite window graph. Each trace suggests a linear restriction on allowable weights. Given provisional weights, a cycle with total above its allowance gives a violated inequality. This exploration and the widths chosen for it are not optimality claims. The verified certificates below use only the displayed integers.

Use **one** colour. Record its independent set on $r$ successive heights. To move one step, allow every independent set on $r+1$ heights and project to its first and last $r$ layers, calling the two records $a,b$. Keep all common earlier centres, whether inside the weighted strip or outside. Height differences of conflicts never exceed $r$ since both sites are later and within the jump of their common centre. Thus these are exactly the local transitions. Charge the weight $z$ on the departing layer.

| Jump | States | Transitions | Maximum potential |
|---:|---:|---:|---:|
| 3 | 6,862 | 40,767 | 792 |
| 4 | 14,196 | 66,382 | 18 |

Starting at zero, update $P(b)$ to at least $P(a)+z-c$ until stationary. The replay verifies $P(a)+z\le P(b)+c$ on **every** transition. Enumeration branches on the least remaining vertex and removes its conflict neighbours when taken. A second count branches on the greatest vertex. Reversing the transitions gives the same maximum excess, since it reverses finite walks. A positive potential is allowed even at the empty window.

A colour class in $H$ layers, followed by empty layers, consequently carries weight at most $cH+\max P$. A fractional cover of all sites must pay at least $H\sum_d w_d/(cH+\max P)$. Passing to arbitrarily large $H$ proves the fractional and integer bounds. Even before taking a limit, $H=708$ and $H=235$ respectively make the right side strictly larger than the old strip price. In particular, proving that no one-step permutation extends would have underestimated the reach of this test.

### Physical charts and the central patch

Place $(d,h)$ at $(h-\max(d,0),h+\min(d,0))+(5r,5r)$. The first three turns use this placement and its first two quarter rotations. For the fourth send $(x,y)$ after the shift to $(y+1,-x)$. With these shifts all destinations and candidate centres stay strictly in their quadrants, so the orders are preserved. In the last chart the eastern side of the next ring precedes the bottom of that next ring. The one-unit displacement implements exactly that tie rule. The checker rebuilds the physical earlier-centre graphs directly on $r+1$ layers in **all four** positions. Increasing both local coordinates merely translates the graph. The finite witnesses fit at radii 722 and 254 respectively, one further for the displayed seam placement. No claim concerns the smallest radii.

In the opposite direction the old LV phases glue with four successive offsets whose sum is zero modulo $2r^2+2r+1$. The two private labels are reused across the quadrants. Use the central tables of radii 8 and 10 and the displaced southeast chart. The replay charges the patch, all overlaps and the seam, comparing the original chart, its raw exterior without patch, and a reduction of the entire colouring modulo the target $2r^2+2r+3$. The latter two have collisions. I tried reassignments of the interior at radii 8, 10, 12 for jump three and 10, 12, 14 for jump four with the exterior fixed, including the intermediate price 44. Local repair left unresolved conflicts. I also attempted colouring at 41 on the 625-site chronology by palette deletion and augmenting paths. None supplied a certified improvement. These heuristic results leave the bounds in the table and on the small board open.

The connection with [the delayed receiver](campaign56_ahead.md) is testable in both directions. Here charging every possible one-colour history proves that no alternative chronology of assignments can circumvent the obstruction. For independent repetitions the product of such charge bounds can fail, as the weight-26 class on the 92 sites demonstrates. The new scalar lower bound therefore improves the no-delay base by finite restriction and passage to the supremum. It supplies no tensorized joint lower bound. Conversely a pair of legal steps in the overlap graph can expose a violated inequality missing from any single layer. A useful next test is to fit the same repeated-window inequalities on a whole orbit of four overlapping charts with finite triangular ends, aiming to exceed 38 on the 625-site board.
