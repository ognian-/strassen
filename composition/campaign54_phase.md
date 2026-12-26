# LIV · Buying the edited locations before seeing the endpoints

[LIII](campaign53_boundaries.md#three-signed-edits-and-moving-endpoints) allowed all choices to depend on the input. Here the margin $m>0$ and error bounds $0\le E,F\le10$ are public. Buy at most three positions in the following table, numbered $6i+j$ from zero. After disclosure of $(e,f)\in[0,E]\times[0,F]$ choose the edit magnitudes at those positions.

$$
\begin{pmatrix}
0&0&u&4096&4096&0\\
4096&4096&0&4096&4096&w\\
4096&4096&u&0&0&w
\end{pmatrix}
\qquad
u=U-e,\quad w=W+f.
$$

$U\simeq3276.40132903984$, $W-U=474204/10^{54}$, with [exact numerators](../artifacts/campaign54/phaseschedule.json). Keep the original minimax classes on 48 histories. The incumbent price must exceed the challenger price by at least $m$. Pay the sum of absolute edits. Negative entries are permitted. Every upper bound fixes the signs in advance too. Every lower bound still holds with adaptive signs.

## Six ranges of loss

Let $p$ be the fully adaptive price at the given endpoints and $P$ its worst value over the rectangle. In fact $P=\max(p(0,0),p(E,0))$. For each plan record **premium** (worst bill minus $P$) and **regret** (worst excess over $p$ at the same endpoints). Use constants

$$
\begin{aligned}
 C&=3584-W,& A&=3584-U,& B&=4096-U,\\
 K&=8704-U-W,& D&=K-1024,& H_0&=4096-K,\\
 J&=U-256,& L&=W-256,& T&=1024+3m .
\end{aligned}
$$

The complete Pareto frontier is $(0,0)$ outside this table. Empty intervals contribute nothing. In a row with two choices delete $(t,t)$ if $t\ge v$.

| Range | $(\text{premium},\text{regret})$ | Costs | Threshold for a joint report |
| --- | --- | --- | --- |
| I · $(C-F,C)$ | $(v,v)$ | $v=C-m$ | $C-f$ |
| II · $(A,A+E)$ | $(0,v)$ or $(t,t)$ | $v=m-A,\ t=A+E-m$ | $A+e$ |
| III · $(B,B+E]$ | $(0,512)$ | $v=512$ | $B+e$ |
| IV · $(D-F,D+E)$ | $(0,v)$ or $(t,t)$ | $v=m-D+F,\ t=D+E-m$ | $D+e-f$ |
| V · $(L,L+F]$ | $(0,v)$ | $v=1664+J-3m/2$ | $L+f$ |
| VI · $(W,W+F]$ | $(0,v)$ | $v=U-8704+2(W+F)+m/3$ | $W+f$ |

In the full square the infimum of margins with a penalty is **297.598670960158…**. At the infimum a common signed plan is still optimal. The unavoidable premium jumps to a right limit of 10 and falls to zero by $C$. All five later ranges allow the same worst bill as the oracle. The third is a warning for endpoint tests. For the standard plan the corner regrets are zero and $m-A-E$, strictly below 512 when $m<B+E$. The worst case is at $e=m-B$.

There is **no loss of feasibility**. Even one triple chosen before $m$ works for all endpoints and margins. Use the final recipe below at margin $\max(m,3585)$. Two locations suffice uniformly exactly through $J-E$, including equality. Above it the endpoint $e=E$ already forces a third.

### Explicit signed schedule

Use the zero-based recipes in [LIII's archive](../artifacts/campaign53/initialphase.json) with affine coordinates $(1,m,e,f)$. Visit the rows in order. The first matching row applies. The two strict stops move to the next support at equality, which keeps the regret zero there.

| Stop | Recipe | Sites | Signs |
| --- | --- | --- | --- |
| $m\le C-F$ | 0 | 5,7,10 | $+--$ |
| $m<A+E$ | 1 | 1,4,5 | $+++$ |
| $m\le B$ | 2 | 4,8,16 | $-++$ |
| $m<D+E$ | 1 | 1,4,5 | $+++$ |
| $m\le J-E$ | 4–6 | 2,4,5 | $+++$ |
| $m\le L$ | 7 | 4,5,14 | $+++$ |
| $m\le W$ | 8–10 | 4,5,17 | $+++$ |
| $m\le3456$ | 11 | 2,4,12 | $---$ |
| $m\le3584$ | 12 | 2,4,12 | $---$ |
| remaining | 13 | 3,7,13 | $+++$ |

Within 4–6 switch after $H_0-e+f$ and $w-768$. Within 8–10 switch after $2w-3328$ and $u$. Extend recipe 1 to $(m+512,512+\max(m,C-f),m)$ and recipe 7 to $(4864-w+m,m,(m-J+e)_+)$. Their challenger bound stays 8961. Zero edits are allowed. For the alternative on II use 2 throughout II. For the alternative on IV use 4 throughout IV. The [symbolic checks](fiftyfour/phaseschedule.py) cover the public widths as variables, the private endpoints, the signs, both price measures and the whole unbounded tail.

### Why there are no other tradeoffs

[Regenerate the policies](fiftyfour/phasesets.py) for all 816 triples, including the 60,152 reduced policies and the 2,448 projections onto pairs. Recheck all the upper witnesses and exclude cheaper edits on the LIII regions. For each of these two exposures per range the price shown is the pointwise minimum.

| Range | First $(e,f)$ | Price | Second $(e,f)$ | Price | Counts of candidate triples |
| --- | --- | --- | --- | --- | --- |
| I | $(0,0)$ | $T$ | $(0,F)$ | $T$ | 1, 1 |
| II | $(0,0)$ | $T-v$ | $(E,0)$ | $T$ | 1, 1 |
| III | $(m-B,0)$ | $T-512$ | $(0,0)$ | $T$ | 1, 35 |
| IV | $(0,F)$ | $T-v$ | $(E,0)$ | $T$ | 32, 1 |
| V | $(0,F)$ | $4864-W-F+2m+(m-J)$ | $(0,0)$ | $6528-W+3m/2$ | 1, 1 |
| VI | $(0,F)$ | $8448-2(W+F)+2m$ | $(0,0)$ | $J+7m/3$ | 2, 1 |

A candidate can pay **strictly below** the listed price plus $v$ for some parameters, using $t$ in place of $v$ on the second exposure of II and IV. Each [query](fiftyfour/_phasebox.py) is existential rational linear arithmetic with Boolean choices. Even allowing the widths and margin to differ between the two queries, the [sets](../artifacts/campaign54/phasesets.json) in each row are disjoint. Thus in I at least one endpoint costs $P+v$ or more. In II and IV a plan with regret below $v$ must cost at least $P+t$ on the second exposure. In the other three rows regret is at least $v$. These bounds and the schedule give the stated frontier.

## The information that buys back optimality

With $m$ public a single bit suffices in every range. Report whether $m$ is at most the last column's threshold. The [recipe pairs](../artifacts/campaign54/phaseflags.json) in order are $(0,1),(1,2),(2,1),(1,4),(7,8),(8,11)$, using the extensions above. At equality either branch works in I, II and IV. In III, V and VI use the left branch. The [sets of possible exact supports](../artifacts/campaign54/phasesets.json) on the opposite sides are disjoint even after union over the widths. Their sizes are 1 and 1 except for 1 and 32 in IV. At the discontinuities this test includes equality on the left. Hence a bit is also necessary inside each range. If the report has to come **before** $m$, different $e$ values can always be separated by a margin in III, different $f$ values by one in V. All endpoint pairs need distinct labels.

With only two sites the [153-pair check](fiftyfour/phasepairs.py) gives a single open range $(H_0-E,H_0+F)$. Sites $(2,4)$ pay $K+e-f+2m$, sites $(4,5)$ pay $4096+m$. Both are feasible there and the oracle takes their minimum. In reverse order the two Pareto pairs are

$$
(0,H_0+F-m),\qquad(m-H_0+E,m-H_0+E)
$$

after deleting a dominated second choice. Below and at the lower end use $(2,4)$. From the upper end through $J-E$ use $(4,5)$ with bill $\max(4096+m,4864-w+2m)$. The only pairs ever beating the more expensive rate below the individual cutoff $H_0-e+f$ are $(2,4)$ and $(11,13)$. Above the cutoff only $(4,5)$ can. This gives the lower bound on both metrics by evaluating at $(0,F)$ and $(E,0)$.

## Separate observers and a general comparison theorem

Both the two-site change and range IV reduce **exactly** to deciding the order of two real readings. Use $x=e$ and $y=f+H_0-m$ in the first case, $x=e$ and $y=f+m-D$ in IV. In IV the two bills are $T$ and $K+e-f+2m$. In both games the excess for choosing the more expensive rate is $|x-y|$. The reduction also applies to arbitrary location menus. In each game the supports ever beating the larger bill on each strict side form [disjoint sets](fiftyfour/phaseflags.py). Replace a support from either set by the plan optimal on its associated side. Elsewhere the old support could do no better than the larger bill. A support in neither set can use either plan. Thus the replacement never increases the cost at any input.

Let independent observers of $x\in[a,b]$ and $y\in[c,d]$ send simultaneous deterministic messages from alphabets of sizes $M,N\ge1$. With $k=2\min(M,N)-1$, the **minimum worst regret** for comparison is

$$
\min\left\{
\frac{(b-c)_+}{k},\quad
\frac{(d-a)_+}{k},\quad
\frac{d-c}{2\min(M-1,N)},\quad
\frac{b-a}{2\min(M,N-1)}
\right\},
$$

omitting zero denominators. At either central margin with widths ten this is $10/\min(2M,2N,M+N-1)$. Two binary reports still leave **$10/3$**, whereas one joint bit suffices for zero.

**Proof.** Loss at most $\rho$ on a product of two message classes requires the same inequality at their extreme points, by continuity. Take the closed interval hull of each class. Trim each cover into an ordered interval partition without increasing the number of labels, by extending to the furthest reachable right end at each step. Endpoints in overlaps can use either label. For the first remaining intervals $[u,v]$ and $[s,t]$, admissibility means $v\le s+\rho$ or $t\le u+\rho$. In the first case remove this $x$ interval against **all** remaining $y$ intervals. In the second remove the $y$ interval. Continue until one list ends.

Compress consecutive removals on the same side. Starting with $x$, the $r$-th $x$ stop is at most $c+(2r-1)\rho$ and the $r$-th $y$ stop at most $c+2r\rho$. If $x$ finishes, $r\le\min(M,N)$ since at least one $y$ interval remains. If $y$ finishes, $r\le\min(M-1,N)$. Starting with $y$ gives the other two bounds. Conversely follow the alternating path of the minimizing term and extend the chosen side to the opposite start plus $\rho$, clipped to its domain. Skip an empty step if this falls short of its own start. These stops reach at least the displayed recurrence until one domain ends. Leave the other side in one final block. This realizes the bound, including point intervals.

For identical ordered grids of $n$ readings the Pareto sizes for exact comparison are $(\lceil n/2\rceil,\lfloor n/2\rfloor+1)$ and the reverse. No class can span an intermediate reading and both sides cannot merge the same adjacent pair. Thus each side needs at least $\lceil n/2\rceil$ labels and together at least $n+1$. Alternating adjacent pairs realizes equality. Shifting one uniform grid by a nonzero amount smaller than its spacing puts an opposite reading strictly between every adjacent pair on each side. Both observers then need all $n$ labels.

[Checks](fiftyfour/phaseinputs.py) enumerate monotone removal words including repetitions for 36 budget pairs and 27 interval pairs. They also allow arbitrary partitions on both grids through size six, including noncontiguous classes, with both half-step shifts. The [tests](../test_composition54_phase.py) reprice 14 boundary and interior examples by scalar minimax on all histories without the policy pruning or linear solver.
