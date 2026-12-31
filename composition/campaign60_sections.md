# When do local Jones answers first fail to fit one state?

[Scope](context/irreducibility_scope.md#1-jones-as-a-test-of-what-the-equations-retain) · [Prediction](sixty/sections.md) · [Returns](campaign60_rings.md) · [Incidence kernel](campaign60_middle.md) · [Checker](sixty/sections.py) · [Private witnesses](../artifacts/campaign60/sections.json)

There are two prices for checking consistency. **Three** answers can first fail together while every pair is legal. The size of the **largest** minimal failure changes with the permitted questions.

| One unknown state | Each branch and the union available | Only the union available |
|---|---:|---:|
| Three of six sites, 20 states | 10 | 8 |
| Four of eight sites, 70 states | 35 | 21 |

Each entry is sharp. Thus on eight sites checking every collection of 21 union answers suffices for global consistency, but checking only collections of twenty fails in general. Permitting an extra instrument allows more complicated failures to be *posed*. This is a different experiment from [recovering an unknown population after damage](campaign60_upgrade.md).

## One chart and three questions

An address is an assignment of distinct roles to sites. On one draw let $P=AB$, $Q=ACD$, $R=P\lor Q$ using the [Jones switches](context/irreducibility.md). Obtain $P$ by suppressing $C$, and $Q$ by suppressing $B$. Each return resets to the same original state. On eight sites all flags are memberships. On six sites pin $A=1$ and assign $B,C,D$ to three sites.

Ask for $(P,Q,R)=(0,0,1)$. For pairs $PQ,PR,QR$, legal settings of $ABCD$ are respectively $0000,1011,1100$. Fill the unused sites to four. On six sites take $BCD=000,011,100$ and fill to three. Every pair has a section. No single state works for all three. The feasible signatures are exactly $000,011,101,111$. Hence this is also the only minimal three-way failure on a single address. If a positive union requires naming a true branch, one bit of external advice suffices and is sometimes necessary since either branch can be exclusively true. The advice has to depend on the draw.

## The private witness argument

A prescription is an answer zero or one to an allowed question. A minimal failure is an inconsistent collection such that dropping any member leaves a solution. Each prescription $i$ has a **private state** $S_i$ realizing all the others. These states are distinct. If a positive answer occurs, every private state except one gives that positive answer. On eight sites the largest positive support is the union, with $15+5-1=19$ states. Thus a failure with a positive answer has size at most 20 there.

For all-negative prescriptions put $p=3,4$. For each $i$ choose a triggering branch $T_i\subset S_i$, of size at most $p-1$. Then $T_i$ meets the complement of every other private state. In a random linear order consider the event that the whole of $T_i$ comes before all $p$ sites outside $S_i$. Any two events exclude one another by the two cross intersections. This proves the set-pairs inequality in the form we need,

$$
 \sum_i \binom{p+|T_i|}{p}^{-1}\le1.
$$

It gives the sharp upper bounds 10 and 35 for negative requests. Require every $Q$ on $p-1$ of the first $2p-1$ sites to vanish. Every $p$-set violates at least one request. To violate just a chosen one, add the unused last site to its support.

## The six-site endpoint

The remaining upper bounds have very small finite proofs. Suppose a minimal failure has more than $k$ members. Fix one requirement, with feasible set $D$. Pick its private state outside $D$ and any $k$ other private states inside $D$. On those $k+1$ points **every point must be cut off singly** by some permitted requirement. Failing this necessary test excludes the entire larger family as well.

By permutation, with branches available the only positive roots are $B$, $CD$ and $B\lor CD$. For $k=10$ their feasible set sizes are 10, 4 and 13. The test visits 10, zero and 2,002 choices respectively. For union questions alone use $k=8$ and include the negative root of size seven. This leaves 9,009 choices for the positive root and none for the negative one. Testing every allowed reading and its complement in each case excludes them all. The [code](sixty/sections.py) constructs the masks from memberships.

For attainment require the following eight positive unions, written $bcd$ for $B\lor CD$ on labels 0 through 5,

$$
 012,\ 324,\ 234,\ 104,\ 103,\ 102,\ 014,\ 013.
$$

In this order the private states have bit masks $26,7,11,13,21,25,14,22$. None of the twenty states meets all eight. In particular the 8-obstruction can have the opposite polarity from the 21-obstruction.

## Eight sites with unions only

**Construction.** For each triple $T$ of $2,3,4,5,6,7$ take $a=\max T$, $b=0$, with $c,d$ the other two members. Require these twenty unions to vanish and add $0312$ with the same requirement. Outside site 0 every state contains one of the twenty triples. With site 0 every state meets one of $4,5,6,7$ or equals $0123$. Each of these four possible maxima occurs. Thus every state fails. The private states are $T\cup\{1\}$ and $0123$ respectively.

A different construction has paired edges $01,12,34$ and three isolated sites $5,6,7$. Take every triple avoiding 7 and containing no paired edge. There are $35-3\cdot5+1=21$. Each triple has a nonisolated vertex $a$. Choose any paired neighbor $b$ and let $c,d$ be the other two sites in the triple. All three edges occur since each leaf can be grouped with 5 and 6. Every four-set contains a pair or one of the selected triples. Adding 7 to each triple gives private states. A connected component with five edges and two isolated sites in the first construction and two nontrivial components in the second give the same obstruction size.

**Reduction.** A larger minimal failure must be all negative. Let $E$ be the graph of its pair branches $ab$ and $G$ its complement. At most three vertices are isolated in $E$, since a state consisting entirely of isolates triggers no prescription. Choose an inclusion-minimal list of prescriptions whose triples $acd$ cover every four-clique of $G$. Denote its size by $f$ and the remaining number by $u$.

* Each remaining prescription owns its pair uniquely. Otherwise its removal would leave both $E$ and the clique cover unchanged. Its private witness contains that pair and no other edge of $E$. Use this pair as its label.
* Each selected triple has a private four-clique relative to the selected list. Use the triple as its label and this clique as its witness. It need not avoid unselected *triples*. It automatically avoids their *pair labels*.

These labels and witnesses meet the same cross-intersection conditions, giving $u/15+f/35\le1$. A counterexample with $u+f\ge22$ therefore has $u\le9$ and $f\ge13$. Also $u\le |E|-1$.

Form the binary incidence matrix of the four-cliques of $G$ against their triangles. The $f$ triples give an identity minor. **Only triangles meeting an endpoint of a pair still used by the selected list can contribute to this minor.** This uses the shared role $a$ of the two branches. Ignoring the shared input would invalidate this restriction.

### Finite proof of the upper bound

Fix a four-clique as the last four sites. There are eleven graphs on the other four up to permutation, obtained directly from the 64 labelled graphs. Sort the four cross-neighborhood masks of the last four. This covers every candidate at least once with $11\binom{19}{4}=42,636$ tests. An edge is eligible for the $u$ unselected roles only if it occurs alone on a four-set.

| Reason excluded | Cases |
|---|---:|
| Fewer than five endpoints | 88 |
| Fewer than thirteen four-cliques | 39,613 |
| Full triangle rank plus eligible count capped at nine falls short | 2,722 |
| Need the endpoint restriction | 213 |

In the last group take every subset of eligible pairs of size at most nine able to reach 22 with the original rank. Remove those pairs from the endpoint supply. Restrict the columns to triangles meeting a remaining endpoint and add the chosen subset size to the resulting rank. The largest sum is 21. The [archive](../artifacts/campaign60/sections.json) reports every terminal count. This also diagnoses why the two branches and the whole response can have different consistency bounds.

### Second proof by degrees

Here is a way to dispense with the graph census. In the binary matrix above the column on a triangle through vertex $v$ is the sum of all triangle columns off $v$ containing the other two vertices. A four-clique containing this pair contributes one or two terms according as it contains or misses $v$. Thus the rank is at most the number of triangles left after deleting **any** one vertex. This also applies to the rows avoiding a specified site after restricting to the other seven sites.

Write $m=|E|$ and take $x$ of maximum degree $D$ in $E$. Each four-set witness above contains at most one edge in $E$. If $D\ge6$ no witness contains $x$. Applying the order argument on the other seven sites gives $u/10+f/20\le1$.

For $3\le D\le5$ put $h=m-D$. At most $t=\binom{7-D}{3}$ independent rows can be added by four-cliques through $x$. Delete a site of minimum degree in $E-x$. At least $k=h-\lfloor2h/7\rfloor$ missing edges of $G$ remain on six vertices. Thus $f\le t+T$ where $T$ bounds triangles on six sites with at most $15-k$ edges.

| $h$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | $\ge8$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $T$ | 20 | 16 | 13 | 11 | 11 | 10 | 10 | 10 | 7 |

For example, bound triangles on $n$ vertices with $e$ edges by removing a minimum-degree vertex. Maximize the previous bound at $(n-1,e-d)$ plus $\binom d2$ over $0\le d\le\lfloor2e/n\rfloor$ with $e-d\le\binom{n-1}2$, starting at zero for $n=2$. This gives the table. At $h\ge8$ the result contradicts $f\ge13$. Otherwise $u\le D+h-1$ gives $u+f\le21$ except for the following checks.

* For $h=0$ the pairs form a star. The selected pairs must use at least four leaves to hit every four-set away from the center. Thus $D\ge4$, $u\le D-4$ and $t+20+u\le21$.
* For $D=3,h=1$ the selected list needs at least three distinct pair edges. Using at most two edges at $x$ would leave at least five vertices off $x$ avoiding the selected leaves. With only one other edge we could find four of them forming a clique of $G$. Using that other edge and at most one edge at $x$ would leave at least four vertices off $x$ avoiding all their endpoints. Again this clique could not be covered. Hence $u\le1$.
* For $D=3,h=6,7$ consider any five missing edges on the six sites. These delete at least $5\cdot4-\sum\binom{d_i}2$ triangles, counting adjacent pairs back. The five-edge degrees $d_i$ are at most three and sum to ten. The sum of the binomials is at most eight. It equals ten minus the number of degrees one or two. With fewer than two such degrees the only possible sequence is $3,3,3,1,0,0$, impossible on four nonisolated vertices. Thus $T$ can be reduced to eight here.

For $D=2$ there are three through eight edges. Delete a minimum-degree vertex. If $k$ edges and $q$ vertices of degree two remain, the same triangle bound on the other seven gives $f\le35-5k+q\le35-4k$.

* At six, seven or eight edges we have $k\ge5,6,6$ respectively, enough with $u\le m-1$.
* At five, if there is an isolate, $k=5$ suffices. Otherwise there are only two degree-two vertices before deletion, so $k=4,q\le2$. At four edges there is an isolate and at most three degree-two vertices since five endpoints are required. Thus $k=4,q\le3$.
* At three edges the graph is a two-edge path and a disjoint edge, with three isolates. Each leaf with the three isolates requires its own incident edge to occur in the selected list. Thus $u=0$ and $f\le35-15+1$.

Finally if $D=1$ there are three or four disjoint edges. With three, delete an isolate to get $f\le20$. At least two edges must occur in the selected list, since otherwise two isolates together with one vertex of each of the other pairs avoid all selected endpoints. With four edges there are only sixteen four-cliques and $u\le3$. This completes the proof.

## What travels back to the other experiments?

This bound concerns agreement on a **single state**. If each affirmative local answer can choose its own state, all the displayed failures disappear. If each request can choose a distribution supported on its own feasible states, the same problem persists when the distributions must glue to one common law with probability-one answers. Indeed its support would supply a state. Other prescribed probabilities need a different test. On one chart the four atomic masses are $1-r,r-p,r-q,p+q-r$ in the order $000,011,101,111$, for branch probabilities $p,q$ and union probability $r$. Nonnegativity is necessary and sufficient on both populations.

The private-state test supplies a finite comparison for [the coalition decision](campaign60_observations.md) and [two overlapping boundaries](campaign60_glue.md). Try replacing exact equality by a shared mass of at least $1-\eta$. In any minimal obstruction of size $k$, the least achievable maximum failure probability is exactly $1/k$. Every draw fails at least one request. Putting equal mass on the private witnesses attains the bound. On a population of size $N$ the minimum failed count per worst request is $\lceil N/k\rceil$, by rounding the same allocation. This conclusion requires neither independence nor a family closed under intersections.
