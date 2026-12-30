# Two decisions on the same advancing Niven point

[Prediction](fiftyeight/walk.md) · [Earlier three clients](campaign57_nivenwalk.md) · [Construction and independent search](fiftyeight/walk.py) · [Schedules](../artifacts/campaign58/walk.json) · [Physical checks](../test_composition58_walk.py)

Let one sender know which of three tasks will be required. First everybody must follow one schedule. Then one bit can split it in two. Finally disclose the whole task. Every branch must preserve its own fully informed minimum at the first horizon when all three minima are attainable. At distance five the **last possible first split forces the final split four ticks earlier**. The trade persists for every larger distance.

## The clock and the answer

Use [the physical 24-clock](campaign57_nivenwalk.md) of squared readings at a positive integer power $k$. A single receiver buys at most one report per date. For $h=1+L+2E\ge2$ tolerate $L$ erased reports and $E$ false reports. Put $s=\lfloor h/2\rfloor,r=h-s$. The hidden initial point up to reflection has bits $x,y$ and the hidden operation has bit $u$. In binary notation $A=x,B=y,C=x+y,D=x+y+u$. The odd dates have types U,Q,U repeated. At optimum U offers $A,B,D$ and Q offers $C,D$. Even dates can be skipped because the only nonconstant offer there is strictly dearer than its U alternative. The respective prices are $(a,b,c,c)$, with $(a,b,c)=(2,3,4)$ for $k$ odd and $(e+3,e+3,e+4)$ for $e=v_2(k)>0$.

At the first joint horizon $T=6h-3$ the unique optimal counts follow from [the distance inequalities](campaign57_nivenwalk.md#arbitrary-damage).

| Task | A | B | C | D |
|---|---:|---:|---:|---:|
| Point | $r$ | $r$ | $s$ | 0 |
| Operation | 0 | 0 | $h$ | $h$ |
| Both | $r$ | $r$ | $s$ | $h$ |

If the first answer comes **after** $w$ U dates, the latest tick through which two histories suffice is exactly
\[
             \boxed{\min\{4h-2,\;6(2s-w)-4\}},
             \qquad 0\le w\le s-1 .
\]
This covers any first time within a gap before the next U. In particular there is no need to specify a preferred unit of precision to get the trade.

## Proof retaining the past

Each U of the common past was blank because point and operation share no purchase there. Every passed Q was $C$, compulsory for operation. Both needs $2r+s+h=3h-s$ purchases out of $3h-1$ odd dates. So $w\le s-1$.

After the first answer, some pair remains together. Either pair involving operation can stay together through at most $6s-2$ by the earlier pair bound. This is strictly earlier than the displayed maximum. Point and both must leave room for all $h$ copies of $D$ after they separate. Hence $4h-2$. They can take only $s$ copies of $C$ in common. Both can afford only $s-1-w$ further blanks. At most $2s-1-w$ Q dates can have passed at separation. Just before Q number $2s-w$ is $6(2s-w)-4$.

Conversely, announce operation versus the other two. For point and both take the first $s$ Q as $C$, and the earliest $2r$ U after those $w$ blanks as $r$ copies each of $A$ then $B$. Point then needs nothing else. For both, buy $h$ copies of $D$ on unused odd dates strictly after the displayed split. To see the room exactly, let $u',q'$ count U and Q passed at that split. The blanks already forced on both are
\[
                    w+(u'-w-2r)_+ +(q'-s)_+ .
\]
If both positive parts contribute, the bound on total dates gives at most $s-1$. If just the Q term contributes use $q'\le2s-1-w$. For just U use $u'\le2h-1$. Hence enough positions remain. Operation buys every Q as $C$ and the first $h$ U after the common past as $D$. There have been at most $s$ Q before U number $s$. This is an actual controller with one early bit and then a conditional bit.

| Distance | Last final split with immediate first answer | Last possible first split | Final split after waiting that long |
|---:|---:|---:|---:|
| 2 | 6 | 0 | 6 |
| 3 | 8 | 0 | 8 |
| 4 | 14 | 4 | 14 |
| 5 | 18 | 4 | 14 |
| 6 | 22 | 6 | 20 |
| 7 | 26 | 6 | 20 |
| 8 | 30 | 10 | 26 |

This also gives a timing obstruction when the sender first learns the task too late. For example at $h=5$, demanding only two histories through 18 forces the first answer **before tick one**.

## An unknown stopping distance

From $T_h$ to $T_{h+1}$ the additional odd positions are U,U,Q. Extend by the following words at these three dates, waiting on intervening even dates.

| Current distance | Point | Operation | Both |
|---|---|---|---|
| even | AB· | D·C | ABD |
| odd | ··C | D·C | D·C |

The count increments are exactly the successive differences of the table. Starting from any optimal triple of schedules at a common horizon therefore serves all later stopping distances without advance notice of the stop. This guarantees the **bills**. Waiting until the new latest possible disclosure at each distance is a different demand. A decision already made cannot be postponed retrospectively.

The independent backward pass intersects viable count states for each possible pair after an actual common prefix at every tick through $h=8$. The constructive pass checks all $w$ through $h=32$ and four more extensions per branch, with the original physical offers, hidden-bit differences and four valuation levels. The proof covers all distances in the stated range. The case $h=1$ has a different first horizon and is outside this count law.
