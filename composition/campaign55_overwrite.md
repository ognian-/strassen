# What an overwrite buys on interval jobs

[Original service and codes](campaign54_hall.md#smallest-sufficient-message-at-a-legal-cut) · [Prices](fiftyfive/overwrite.py) · [Data](../artifacts/campaign55/overwrite.json) · [Literal checks](../test_composition55_overwrite.py)

Use the LIV workload of $n\ge2$ named, nonempty intervals on $m\ge n$ sites. The sole output is feasibility of assigning each job a distinct permitted site. The leaf order and table types are public. Keep $B_t$ for the number of different continuation responses after $t$ jobs including the failure class, $b_t=\lceil\log_2 B_t\rceil$, $L=\binom{m+1}2$, $b=\lceil\log_2 L\rceil$. A full literal arrives on a $b$-bit register before consumption. An atomic table can now overwrite its input registers. We charge packed table payload separately. This model excludes temporary workspace inside the lookup, timing and address circuitry.

## A sharp peak and a different cost of editing

The exact peak, even allowing arbitrary fan-in and any fixed order reading each leaf once, is
\[
                        b+\max_{0\le i<n} b_i .
\]
Before the next input the machine must distinguish all $B_i$ responses. Otherwise the LIV common continuation on an interval and whole-line fillers forces a wrong answer. Those bits coexist with the next literal. This lower bound holds for every fixed order. Streaming the dense profile ranks by the LIV update attains it since the new output may overwrite its operands. The final bit fits. Even when using only pre-encoded children, first re-encode each literal in place at width $b_1\le b$. The binary recurrence reduces to
\[
 P_1=b,\qquad P_t=\min_{1\le i<t}\max(P_i,b_i+P_{t-i},b_t).
\]
At twelve jobs and twelve sites the exact peak drops to 31 bits. The largest attained response width is 24.

Now let a continuation delete arbitrary names without disclosing their old intervals, followed by refills to $n$ and a fresh feasibility decision. Assume $t$ public names, even allowing temporarily infeasible lists. The exact alphabet becomes $B_1^t$. Each surviving interval is either a specific interval of length below $n$ or one common long type. Such types suffice by replacing jobs one at a time using singleton equivalence in the whole workload. Conversely, delete all but one specified name. If its types differ, choose a short interval containing one job and excluding the other in the sense of containment. Fill with as many copies of that interval as its length and then full-line jobs. Exactly one placement fails. This works at every name, proving necessity and giving an update-closed code for future deletions too. At twelve sites and eleven names this takes 70 fixed bits instead of twelve. Deleting a disclosed old interval or promising feasible intermediate lists changes the experiment.

## The cheapest final table for every size

A final join of encoded nonempty groups of sizes $t_i$ uses one packed output bit per tuple, $\prod B_{t_i}$. These are rectangular tables with one direct address per tuple. Within that model the minimum is
\[
  B_1B_{n-1},\qquad B_1=\binom{n+1}{2}+(m-n)(n-1).
\]
Coalescing groups cannot increase the price since the joined response is a function of its two inputs and all joined classes occur. It remains to compare binary splits.

For $\delta=m-n$ and $f=n-t$, the live count $A_t=B_t-{\bf1}_{t\ge2}$ has the useful form
\[
 A_t=[x^t]\,(1-fx)^{-\delta}\prod_{j=1}^{f+1}(1-jx)^{-1}
 =h_t(S_f),\qquad S_f=(1,\ldots,f+1,\underbrace{f,\ldots,f}_{\delta}).
\]
Before the final block is introduced in the LIV partition description, each free return has as many choices as there are blocks already present. Afterwards there are $f$ ordinary choices and one saturated one. With $r$ saturated returns the last segment contributes $x^r/(1-fx)^{r+1}$. Sum over $r\ge\delta$ and remove the compulsory factor $x^\delta$. This proves the formula including $f=0$.

Take $2\le i\le n/2$, $f=n-i$. The complete homogeneous sums satisfy
\[
 A_{n-1}\le h_f(S_1)h_{i-1}(S_1)
             \le (2/3)^f A_f(3+\delta)^{i-1}.
\]
Split each monomial at degree $f$ for the first bound. Every entry of $S_1$ can be matched to a distinct entry at least $3/2$ as large in $S_i$, giving the second. Also $A_i\ge(\sum S_f)^i/i!$ by multinomial expansion, $\sum S_f\ge f(3+\delta)$, and $B_1\le4\sum S_f$ since $n\le2f$. Hence
\[
 \frac{A_i A_f}{B_1 A_{n-1}}\ \ge\
 \frac{(3/2)^f f^{i-1}}{4i!}.
\]
For $f\ge3$ this is at least $81/64$ by increasing $i$ to $f$ and checking growth from $f=3$. For $f=2$ replace 4 by $5/3$ in the denominator by the exact $B_1$ formula, giving $27/20$. Since $A_{n-1}\ge2^n-1\ge15$, these strict margins absorb the additional failure state. No interior binary split is as cheap.

The live rows in the $n-1$ group also have a concrete form. A job can finish iff its interval intersects the set of sites which can be left free in some earlier assignment. This set has at least $\delta+1$ sites by taking one assignment. Conversely pin every site outside such a set by a singleton and use full-line fillers. Every site in the set can be left free. Singleton queries distinguish the sets. Thus $B_{n-1}=1+\sum_{j=0}^{n-1}\binom mj$ for $n\ge3$. At tight capacity the final table already costs $\binom{n+1}2\,2^n$ bits. Computing directly with free sets can avoid installing a rectangular table.

## Charging the installed collection changes the decision

For a fixed binary tree pay $L b_1$ once for leaf conversion and $B_i B_j b_{i+j}$ once per distinct unordered join size $(i,j)$, allowing full reuse. An exact lower certificate keeps all the tables on the larger side at each root and charges the new root, which cannot occur below it. Minimize this sum over splits recursively. In the following range the bound is attained. Either the stream realizes it, or a size-two group joins a stream on $n-2$ jobs. The size-two table already occurs inside that stream. These are constructive upper bounds with a matching minimum over all binary trees.

| Jobs and sites | Least peak | Least final table | All stream tables | Least total store | Peak on that construction |
| --- | ---: | ---: | ---: | ---: | ---: |
| 4,4 | 9 | 160 | 1,740 | 1,216 | 13 |
| 5,5 | 11 | 480 | 15,870 | 14,571 | 15 |
| 5,10 | 16 | 13,545 | 456,765 | 456,765 | 16 |
| 12,12 | 31 | 319,488 | 48,165,336,960 | 48,165,336,960 | 31 |

All entries count bits. For $2\le n\le64$ and $n\le m\le4n$ the strict saving occurs exactly at four jobs throughout this range and at five jobs with $m=5,\ldots,9$. The independent tests enumerate every ordered binary tree for three site budgets through eight jobs. The archive adds selected large sizes through 512 jobs using address bits for the large table counts. A uniform theorem on minimizing **all** installed tables is open. The overwrite and final-table theorems are unrestricted in size under their stated tariffs.
