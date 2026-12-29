# The movement cost of naming the operation

[Design](fiftyseven/freecut.md) · [Moves and literal common prefixes](fiftyseven/freecut.py) · [Results](../artifacts/campaign57/freecut.json) · [Independent replay](../test_composition57_freecut.py)

One common marked home, three named, read-only steps on the supplied clock. A call advances a single position by its assigned step and reads only the return bit. A synchronized tick consists of two calls, in either order. The sum walks the first then the second lap against the result lap. The product walks inner laps against the result, with one mandatory outer call **after** each inner return, including a tie with the result. It rejects if one side ends first. The sum needs at most two simultaneous positions, the product three. A finished lap releases its position. The names of the steps stay distinct even on equal durations. No time, angle, counter, rewind, new output or subgroup query. The [control programs](lvii_pilot/calendar.py) make this convention explicit.

Suppose the first input or inner lap has duration $u$, the other $v$, the proposed result $r$. Write $t=\min(uv,r)$. On a paid return every started position continues forward to its first home after release. Drain calls may interleave freely. The prices below cover this menu. An instance-specific minimum can require advance information about the steps.

| Walk | Stop at verdict | Finish at home |
|---|---:|---:|
| Sum | $2\min(u+v,r)$ | $r+u+[r>u]v$ |
| Product | $2t+\lfloor t/u\rfloor$ | $r+\lceil t/u\rceil u+[t\ge u]v$ |

Each completed inner lap contributes one outer call. Finishing the current lap of each live position gives the last column. In particular at $r=u$ the product pays for a full outer lap and the sum pays nothing on that position.

## Latest free disclosure

Keep both operations possible, with their own first choices and only actions common to two optimal scripts. Count physical translations. If the chosen first steps differ they can share the initial result call and must then split. For a common choice the answer is

| Case | Stop at verdict | Finish at home |
|---|---:|---:|
| $r\le u$ | $2r$ | $u+r$ |
| $r>u,\ v=1$ | $2u+1$ | $u+1+r$ |
| $r>u,\ v>1$ | $2u+2$ | $2u+2$ |

In the first case the two calls of every tick agree and any unfinished first lap drains identically. At equality the sum is finished. In the second the single call on the second input ends the product, and home pricing lets both finish the result lap. In the last case they can share the first $u$ ticks, then the second input, then the result. The product must next call the first input. The sum can never call it again. The forced outer call rules out all other ways of extending this shared prefix.

Write $m\ge n$ for the two input lengths. Without a home requirement take $m$ first. It minimizes the floor charge, and either order of the sum is optimal. With return, below $n$ take $n$ first. For $n<r\le m$ take $m$ first, as starting the shorter lap turns on both input charges and $\lceil r/n\rceil n\ge r$. At $r=m$ compare $m+n$ with $m+\lceil m/n\rceil n$. Above $m$ the sum is indifferent and can match whichever product is cheaper. Equal inputs always agree.

The **only** forced split after one call is $r=n<m$ with paid return. The sum buys $n$ first. The product buys $m$ first, avoiding any activation of the outer lap. If required to agree on the second call, the least worst excess is $\min(n,m-n)$. This can reach half the whole clock. For example $(2,4,2)$ has prices $4,6$ and a shared first result call. The next obligation is the 2-step for one client and the 4-step for the other. Even after an identical result call the legal optimal continuations differ.

| Clock | Conflicting layer triples | Point triples | Largest loss |
|---:|---:|---:|---:|
| 36 | 72 | 3,882 | 18 |
| 60 | 132 | 15,002 | 30 |
| 70 | 56 | 39,330 | 35 |
| 308 | 132 | 2,584,298 | 154 |

The verifier used every ordered layer triple, both input orders and both serializations at **every** paired tick. It compared literal prices and common actions with the formulas. Multiplicities count all ordered step triples. Reversing any step or changing its generator preserves the entire flag word, including its initial phase at home. No reset is charged or needed. On 308 a fixed first input costs 9,969,455,465 open product calls and 14,907,909,862 home product calls in aggregate. The instance-wise minima are 9,897,467,497 and 13,383,094,144. The archive gives fixed and optimal prices on each board. The four totals in each row are the deepest free prefix, minimum sum cost, minimum product cost and prefix using the left input for both. Prefixes include the permitted drain.

## Extra instruments and fault model

An alternative two-position product buys a subgroup-inclusion bit for the second input and result, then membership on the result position. If $v\nmid r$ it stops immediately. Otherwise compare $u$ against the first entry into the subgroup at time $r/v$. Pay $2\min(u,r/v)$ calls and $\min(u,r/v)$ membership tests, or $u+r$ calls through home. For **both** orientations together on 308 this buys 58,436,224 inclusion tests, 182,940,558 membership tests and 365,881,116 open calls or 13,655,458,058 home calls. The [two-position flag-only program](campaign57_twolaps.md) avoids both extra sensors. These are different budgets.

A single missed true return can change either verdict in either direction. On the sum, a first or second lap miss extends its length by that lap. On the product one missed inner flag delays the outer sequence by $u$, and a missed outer flag doubles its length. A missed result flag doubles $r$. Only a flag actually visited by the uncorrupted run is eligible. The archive counts locations on both orientations of the layer board, without point weighting, and keeps actual moves through false acceptance and false rejection for each role. A visible erasure of a promised positive can be filled immediately. An erasure that could hide zero has a different price.

For online protection keep one independent mirror for each active cursor, buy both calls before branching, and take their Boolean union (read a marked erasure as zero). With a single lost true bit or single indicated erasure the clean call stream follows by induction. This doubles the movement and peak live positions, preserves the cut and uses no advance alarm. It is an upper bound. [Post-verdict repair](campaign57_stopped.md) keeps the suspended positions and tape. [Full first-lap records](campaign57_missed.md) pay for a separate counted instrument. Those two routes admit different remedies.
