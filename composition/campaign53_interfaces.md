# Campaign LIII · Which interface carries enough information?

## Two marked response games with one invalid-reply balance

[The old measured object](campaign52_decisions.md#tariff-faces-in-the-marked-comparison) is a paired identification game. We now **compose two games**. The second instance is independent, its substitution allowance is new, and the balance $f\in\{0,1,2\}$ of flagged invalids continues from the first instance. We use exactly one alphabet convention and tariff in both games.

* A row, column or pair costs $9,8,p$ respectively. An invalid reply reduces $f$ by one. At $f=2$ that answer also adds $u,v,4$ respectively.
* The hidden cell starts with substitution allowance $i$ in the first game, $j$ in the second. A valid reply consumes one unit from each possible cell it contradicts. A negative balance removes the cell. Keep the prior finite rectangle, or its anonymous alphabet version which names a fresh row or column on first occurrence and keeps a separate remainder. As in the original problem, actions permitting a valid self-loop are excluded.
* A row-only valid reply equal to a designated name at $f=2$ costs an extra $d$. The first game designates name 0. Upon exact identification, pass mark $m=0$ if the true row is 0 and $m=1$ otherwise. This designates the charged name in game two. For anonymous symbols these names mean first and second in the local order of disclosure. We keep this convention even when that second name has yet to occur.
* With erasure at the boundary, only the remaining invalid balance is disclosed to the second policy. No first-game transcript, invoice or running fee signal is available. The final objective is worst total expenditure. One reliable bit can restore $m$. Let $S$ and $H$ be the optimal prices with the mark shown and hidden respectively.

This is a finite decision test motivated by marked exchanges and their composition. It establishes no theorem for the Beilinson–Drinfeld construction.

### The first failure

Start with $f=2$. With fewer invalids the reply fee can never fire. Minimize **total** substitution allowance $i+j$. The first anonymous failure is at $(1,0)$. At order zero the first anonymous game can only identify its first row. The first binary failure is at $(0,2)$. In the binary game at second-stage orders 0 and 1, any pair of upper budgets individually achievable under the two possible marks can be achieved by a **single** downstream policy. This is stronger than equality of the two scalar optimum values.

Here are four [exact calculations](../artifacts/campaign53/serial.json). The last column charges both problems with a fresh balance of two as a control.

| Alphabet | $(i,j)$ | $(p,u,v,d)$ | $S,H$ | Reset $S,H$ |
| --- | --- | --- | --- | --- |
| Anonymous | $(1,0)$ | $(65/4,21/2,12,3/4)$ | $350/4,351/4$ | $465/4,465/4$ |
| Binary | $(0,2)$ | $(134/7,12,185/7,10)$ | $942/7,944/7$ | $1152/7,1154/7$ |
| Anonymous | $(1,1)$ | $(23,18,19,17)$ | $148,151$ | $170,176$ |
| Anonymous | $(2,2)$ | $(17,11,8,1)$ | $166,167$ | $194,195$ |

Reversing the two orders of either of the first two examples removes its positive loss. Even the question of whether an internal mark has a price depends on where the cut occurs. Across the four old LII witness tariffs, all shared-balance prices agree under erasure for the first two. For the other two, the losses are $3/100$ in each of the anonymous $(1,2)$ and $(2,2)$ cases. The [full test](fiftythree/serial.py) covers both alphabets, all nine allocations in $\{0,1,2\}^2$, the three starting balances and zero reply fees.

### Carry the feasible pairs before minimizing

[The recursion](fiftythree/_serial.py) stores nondominated achievable pairs of downstream worst prices under mark 0 and mark 1. For a fixed request use an independent continuation per observable answer, add the two charges for that answer and combine answers by coordinate maxima. Union across requests and discard dominated pairs. This represents one common deterministic tree. For $f<2$ both coordinates agree and only the cheapest pair survives.

For disclosure use each coordinate minimum as a terminal price in the first game. For erasure choose a downstream pair first, optimize the first game with its two terminal prices, then minimize over pairs. This order accounts for correlation between the cost already spent and the mark at termination. For the first example, the last downstream frontier in quarters is $(182,182),(183,180)$. The coordinate minima give 350 in the composition. Both available pairs give 351. For the binary example in sevenths, the two separate minima both equal 808. The cheapest common composition uses $(810,810)$.

[The independent threshold test](fiftythree/_join.py) takes two symbolic downstream limits. At a terminal compare both total path charges with the corresponding limits. A valid request must satisfy every child, while an internal decision may select any request. Use the same recursion with a single test for the separate requirements. Simultaneous feasibility of the separate requirements with failure of the joint test is unsatisfiable for binary orders 0 and 1 over the nonnegative tariff cone. All tests are over rational linear arithmetic with Boolean connectives. The comparisons apply to real tariffs too.


### An exact reply-fee window

Take the anonymous game of orders $(i,0)$ and cap each of $p,u,v$ by $R\ge0$. Fix any $d\ge0$. At **both** $i=1,2$ the largest possible loss from erasing the mark is

$$
\max_{0\le p,u,v\le R}(H-S)=
\max\left(0,\min\left(\frac{(i+1)d-1}{2},1-id,R-16\right)\right).
$$

In particular the positive interval for $R>16$ is $(1/(i+1),1/i)$. With a large enough cap, peak fees are $3/4$ and $3/7$, with losses $1/4$ and $1/7$. Testing only integer reply fees cannot detect either phenomenon.

At order zero in the second game there are just five sequences of valid replies before solving or seeing a first invalid. Ask a pair, row then column, row then pair, column then row, or column then pair. In the anonymous model the valid answer in each case is determined. On a first invalid, the remaining balance is one and no further marked charge is possible. Continue optimally from there. This yields exactly five candidate downstream pairs, some possibly dominated.

[For an upper bound](fiftythree/_joined.py), represent the prices of those five continuations by minima and maxima of affine terms. For the first game, at every terminal test the path bill plus the corresponding known continuation cost against a threshold $h$. Require success with the coordinate minima and failure for **every** common pair at threshold $t$. This tests $S\le h$ and $H>t$. At $t=h$ there is no solution for $p\le16$, $(i+1)d\le1$ or $id\ge1$. In the interior, require separately $t-h$ at least each of the three displayed bounds with $p$ replacing $R$. Each system is unsatisfiable, proving the upper bound. These tests use all first-game policies.

For a matching construction let $q$ be any positive number through the claimed maximum. Set
$$
p=16+q,\qquad u=10+2q,\qquad v=12.
$$
All three obey the cap. A second evaluation directly compares the composed min and max expressions after substitution. On the triangle $q\ge0,\ 1+2q\le(i+1)d,\ id\le1-q$ it certifies
$$
S=62+25i+2q,\qquad H=62+25i+3q.
$$
See [order one](fiftythree/descent.py) and [order two](fiftythree/trianglefees.py). At a zero maximum, disclosure cannot hurt, which finishes the remaining cases. Both inequalities are sensitive to carrying the shared fault balance across the cut.

At order three the same constructive equations hold on [71 exact points](../artifacts/campaign53/threefees.json), covering all multiples of $1/120$ in the triangle. This is a grid check of the construction. Whether the bound and construction hold for all orders is open. The next test is a uniform argument for the proposed peak $1/(3i+1)$ at $d=3/(3i+1)$.

## Full reassignments of complete acquisitions

Retain the per-label catalogue in the [LII comparison](campaign52_decisions.md#timing-and-identity). Reassign **complete acquisitions**, preserving each named multiplicity. There are 420 words on counts $(4,2,2)$ in each of runs 0,1,2 and 70 on $(4,4)$ in run 3. Price an edit by the number of the 28 unordered temporal pairs whose equality indicator changes. Separately count interchanges of two positions. A single swap of different labels of multiplicities $a,b$ flips $2(a+b-2)$ indicators. The pair being swapped stays unequal.

For every word and both lifetime limits [recompute the purchase bill](fiftythree/_versions.py). A service date takes three writes over two consecutive positions, split either way. One additional write elsewhere is possible at cap four. Restrict writes to occurrences followed by reuse. There is room for every lifetime write, so discarding an already paid record cannot help. At fixed write dates the sum of the separate label optima is exact. Each recursion charges a purchase after observing the current gain. The [full archive](../artifacts/campaign53/versions.json) keeps optimal bills and date sets, the equality distance, and the distance in the interchange graph from the original word. It agrees with the prior values on all individual swaps.

| Runs | Write cap | Reassigned words with changed optimal dates | With disjoint dates | Minimum equalities changed for either |
| --- | ---: | ---: | ---: | ---: |
| 0–2 each | 3 | 190 | 150 | 8 |
| 0–2 each | 4 | 378 | 378 | 8 |
| 3 | 3 | 50 | 50 | 12 |
| 3 | 4 | 50 | 50 | 12 |

**One interchange reaches the nearest change in every control.** In fact repeating the test with every legal word as baseline always gives the same minimum distance by a swap as by an arbitrary reassignment. For three writes and counts $(4,2,2)$ there are 90 baselines where four equality changes can change the optimum set, including 30 where that distance can force disjointness. For four writes the counts are 30 and six. All remaining distances are eight. On $(4,4)$ they are twelve.

Increasing the bill is a different target. At three writes on runs 0–2 just four words increase it. The closest in equality distance needs twelve flips and three interchanges, while the closest in interchanges needs two and flips fourteen. A cheap geometric change to the observed graph can be a more expensive rearrangement to implement.

### Paying to learn a service date

The 420 and 70 words reduce to 210 and 35 equality graphs. Within each graph all optima and bills agree, checked for the physical catalogues in these controls. A different catalogue needs its own check. Ask a fixed subset of the 28 equality questions, each at most once. The result below gives exact minimum counts to choose one optimum, list every optimum, or state the minimum bill. In the joint case both limits must be supported. The two numbers in each entry are for honest answers and for at most one undisclosed false answer.

| Multiplicities | Cap | Choose | List | Bill |
| --- | --- | ---: | ---: | ---: |
| 4,2,2 | 3 | 10 / 18 | 11 / 19 | 10 / 16 |
| 4,2,2 | 4 | 10 / 16 | 11 / 18 | 10 / 15 |
| 4,2,2 | Both | 11 / 18 | 11 / 19 | 11 / 16 |
| 4,4 | 3 | 2 / 6 | 4 / 8 | 2 / 6 |
| 4,4 | 4 | 4 / 8 | 5 / 9 | 4 / 8 |
| 4,4 | Both | 4 / 8 | 5 / 9 | 4 / 8 |

Two histories with disjoint answers must differ on one or three selected questions respectively. [The lower test](fiftythree/queries.py) takes minimal difference masks and imposes those counts by Boolean clauses. Test increasing cardinalities with a totalizer. A first satisfying candidate must also pass the **whole intersection** test for every possible received word. If some answer family has empty intersection, at least one currently unasked question must vary on the offending histories. Otherwise the same received word remains possible for all. The [36 optima](../artifacts/campaign53/queries.json) need no extra cuts. Thus pairwise obligations reach the exact bound on this panel. In the normal problem in [the boundary study](campaign53_boundaries.md#every-normal-and-every-erasure-count-on-the-variation-panel) they provably miss a triple.


## Computing the Walsh choice

Give Walsh unit price and the matrix workload relative price $r>1$. Use the actual LII instances with a common height pair. Read $u_j=\lfloor p[j]/2\rfloor$ at height $j$, where $p$ places the output labels. This is a length-four word of weight two. In increasing order label the eight possible defect cells $0,5,24,29,34,39,58,63$ by their three-bit indices $xyz$. Exactly three are present. Write $g_{xy}$ for the OR over the two values of $z$.

Choose $P=(1,2)$ unless this bit is set. Then choose $Q=(0,2)$.
$$
 b=[u_0=u_3]\,[g_{1-u_0,0}g_{1-u_0,1}=0].
$$

[Rebuilding the costs](fiftythree/hubs.py) retains both workloads before quotienting. The 576 Walsh rows yield two normalized profiles occurring 480 and 96 times. For each of the 1,344 matrix rows and both profiles write the price vector as $A+rB$, subtracting the individual minima. Minimize $(A+B,B)$ lexicographically. Every optimum has slope zero, so the same answers work throughout the open half-line. At bit zero $P$ is unique. At bit one either $Q$ or $(1,3)$ works. Both outcomes occur, so one joint bit is necessary. A separate public message about **each** input needs at least three symbols on each side. Indeed their response rows and columns each have exactly three distinct patterns, which also suffice.

If the final bit is reversed in the displayed decoder, the actual losses are $r-1$ on 165,888 cases, one on 589,824 and $r+1$ on 18,432. Ignoring the bit and always using $P$ costs at most $r-1$. With one possible transmission error between two parties, three copies of the final bit are necessary and sufficient using fixed binary messages. The computing cost when the error can strike an *input read* is different.

| Public coordinates | Fixed | Fixed, one lie | Adaptive | Adaptive, one lie |
| --- | ---: | ---: | ---: | ---: |
| Placement and raw cells | 8 | 20 | 6 | 11 |
| Placement and grouped bits | 6 | 18 | 4 | 8 |

A query costs one. Repeated reads are allowed, with at most one false reply overall in the noisy columns. Storing all four grouped bits separately first costs four binary OR operations and four positions. The table charges reads of the stated public representation. It gives no circuit lower bound for building this representation.

* Fixed measurements require distance one or three on every opposite-answer pair. The minimal difference supports split. On placement they form the complete bipartite graph between endpoints and interior. Among the eight raw defect bits they form the complete four-partite graph with pairs grouped by $xy$. With grouped bits they are all four singletons. Sum the minimum covers or integer covers with edge demand three. For example in the raw defect graph a single part can use multiplicity one, with all other parts at two. Two disjoint inter-part edges alone would miss most of this cost. The [archive](../artifacts/campaign53/hubs.json) includes the complete masks and counts of minimum assignments.
* [Adaptive search](fiftythree/_hub.py) tracks sets $(U,S)$ with the lie unused or spent. For a test with truth set $E$ and answer yes the successor is $(U\cap E,(S\cap E)\cup(U\setminus E))$. Complement $E$ for no. Stop when every possible input agrees. A constant test can be skipped since an honest reply retains the whole state. At each depth try every remaining test and require both replies to succeed. The raw and grouped games have 336 and 60 distinct promises. The largest search memoized 4,887,106 states including depth. We replay the extracted trees on every underlying promise with a lie at every reachable first lie position. The 11-read tree takes at most ten reads when all replies are true.

These tests use the same search obligation as the service panels. In the fixed problem replacing a raw group by one public summary creates a singleton conflict. It makes that coordinate mandatory even though the total cost falls.
