# Campaign LIV · Which interval decisions can share a message?

[Scope](campaign54_plan.md) · [LIII](campaign53_decisions.md#named-hall-tests-on-intervals) · [Tests](../test_composition54_hall.py)

There are $n$ named jobs with nonempty site intervals on $[1,m]$, $m\ge n$. A job occupies one site and a site can serve one job. We ask only for feasibility. Three prices differ. A static list of named tests pays for the union of the neighborhoods of each specified group. A geometric test asks how many jobs lie wholly inside one site interval. A message at a cut must serve every legal completion on the other side. None of the following counts promises a particular allocation.

## How many endpoint ranks can be hidden?

Both endpoint orders refine ties. Write $L_i,R_i$ for left and right ranks, starting at one. Recall LIII's minimum list. Take the sets
$$
S(a,b)=\{i:L_i\ge a,\ R_i\le b\},\qquad |S|\ge2,
$$
where both thresholds occur among members, possibly at the **same** job. In the tight case $m=n$ also require $a=1$, $b=n$ or someone in the opposite quadrant $L_i<a,R_i>b$. With a spare site omit this filter. Every retained set has its own instance on which it is the only failed named test. Thus for partial orders the unique minimum is the **union** over completions.

**Absolute ranks for $h$ public names.** Let $u=n-h$. For each threshold pair keep the public part $S$ of the quadrant. Write $p$ for the number of unfilled left ranks at least $a$ and $q$ for unfilled right ranks at most $b$. Each pair $(S,t)$ surviving the following conditions contributes $\binom{u}{t}$ once, even if several threshold pairs supply it.

* Require $\max(0,p+q-u,2-|S|)\le t\le\min(p,q)$. Each known threshold owner must belong to $S$. A threshold in a hole requires $t>0$.
* For tight capacity with $a>1,b<n$, require either a public name in the opposite quadrant or $u-p-q+t>0$.

Indeed the four cell counts for the remaining names are $t,p-t,q-t,u-p-q+t$. We may place any $t$ of the unknown names in the desired quadrant, filling its threshold holes first. This proves sufficiency as well as necessity, including diagonal cases.

**Only relative ranks for the public names.** Choose any public quadrant at its public extremes, including singletons, or the empty set. Adjoin any unknown subset giving at least two members. Only for a nonempty public part, tight capacity and *all* unknowns chosen must the public extremes pass the tight filter within the public order. For a proper subset put an omitted unknown outside on both axes. With an empty public part use the opposite quadrant for all public jobs. Place chosen unknowns inside at will, respecting the known orders. Conversely, if the public filter fails, earlier public names all have small enough right rank and later right ranks all have large enough left rank. Moving either extreme outward past an omitted public name would include it. Without an omitted unknown the full filter then fails too.

In either model the count is at most $(n^2+1)2^u$. Even with absolute ranks, take $a,b$ at holes with $p=q=t=\lfloor u/2\rfloor$ for $u\ge4$. Every choice of those $t$ unknowns occurs with the same public part and at least one opposite unknown. This gives at least $\binom{u}{\lfloor u/2\rfloor}$. Uniformly over the disclosures, polynomial size is equivalent to $u=O(\log n)$, superpolynomial growth follows for $u=\omega(\log n)$ and exponential growth in $n$ requires and suffices to have $u=\Omega(n)$. Free orders cost $2^n-n-1$. Even fixing the two equal-length halves and their multiplicities on $2r$ names leaves $\binom{2r}{r+1}$ private majority failures.

[The census](../artifacts/campaign54/rankholes.json) constructs all completions through five jobs and checks both absolute and relative lists by actual masks. It replays every diagonal and the equal halves through $r=7$. At $n=16,u=4$, the first twelve ranks on both axes cost 48 tests at tight capacity. Spacing those ranks at $1+\lfloor16i/12\rfloor$ costs 384. Just their relative common order costs 1,192. An unrestricted joint disclosure of the two rank sequences on fixed names takes $\lceil\log_2((n)_h^2)\rceil$ or $\lceil\log_2(h!^2)\rceil$ bits respectively, 80 and 58 here. Sending the name set separately costs another 11 bits. These are worst fixed-width addresses over all prescriptions. A prearranged order costs zero to disclose.

**Geometric alternative.** With free orders the unique minimum common list consists of every window of length 1 through $n-1$, giving $(n-1)(2m+2-n)/2$ tests. Any failed union has an overloaded connected component. To force a particular length-$d$ window, give it to $d+1$ jobs and everyone else the full interval. No other window fails. A chosen test costs the ceiling logarithm of the list size to address, free in a fixed traversal. Its count costs up to $\lceil\log_2(n+1)\rceil$ further bits, or one for a threshold response. That is a different interface from sending endpoint orders.

## A sharp formula for any number of moving jobs

Give the actual fixed intervals $F$ of $k$ jobs. The other $u=n-k>0$ move independently to arbitrary intervals. One fixed failure suffices if $F$ itself is infeasible. Otherwise put
$$
F_J=\{i\in F:I_i\subseteq J\},\qquad s(J)=|J|-|F_J|.
$$
Let $L$ be the union of all tight fixed name sets, whose neighborhood has size equal to their cardinality. This union is tight by submodularity and feasibility. It equals the union of $F_J$ over windows with $s(J)=0$, by taking components. For each $0\le r<u$, take the inclusion-maximal windows of slack at most $r$. Each has slack exactly $r$. The whole line has slack at least $u$ and one extra site raises slack by at most one. Let $c_r$ count the **distinct** cores $F_J\setminus L$ in that layer, including the empty core if attained. Then the minimum number of named tests is
$$
\boxed{\displaystyle\sum_{q=1}^u\binom uq c_{q-1}} .
$$

For each set $T$ of $q$ movers and each core use $T\cup F_J\cup L$. A failed window contains at least its slack plus one movers. Choose exactly that many, enlarge to a maximal window in the layer and add $L$. Adding a tight set cannot repair a deficit, since its intersection with the tested names is feasible.

For necessity give the movers in $T$ exactly $J$ and every other mover the full line. A failed test uses no other mover. For a fixed part $S$, the excess $|N(S)\cup J|-|S|$ is at least $q-1$ where $N$ denotes the union of neighborhoods. The connected component containing $J$ has slack at least $q-1$ and every other component is feasible. A failure therefore uses all $q$ movers and equality. Strict enlargement of that component is impossible by maximality, and equality includes every fixed job inside $J$. Every other component is tight. Thus $S\setminus L=F_J\setminus L$. These private demands force disjoint sets of possible tests. In particular one moving neighborhood costs **at most one test**, sharpening the previous quadratic upper bound.

### The first three slack layers

Write $d=k-|L|$. The sharp individual bounds are
$$
c_0=\mathbf1_{L\ne\varnothing},\qquad
c_1\le d+1,\qquad c_2\le\lfloor 3d/2\rfloor+1,\qquad
c_r\le\max(1,2d)\quad(r\ge3).
$$

Delete the sites of $N(L)$ and close the gaps. Each remaining job is still a nonempty interval. Each nonempty window now has slack at least one, or a tight subset could be added to $L$. Maximal positive-layer windows project to maximal windows of the same slack and core. Indeed every tight component touching or adjacent to the window can be adjoined at no slack increase, hence is already included. Conversely a larger projected window lifts by adjoining all intervening and bordering tight components. Their jobs exactly pay for their sites.

Maximal windows form an antichain, with both ends strictly increasing. A fixed job belongs to a consecutive run. There are at most $2d$ entries and exits including the initial and final empty set, whence at most $2d-1$ distinct nonempty cores for $d>0$. At slack one two distinct maximal windows cannot share a job. Their union has slack at least two, while their intersection containing that job has slack at least one, contrary to submodularity.

At slack two take in order one representative per distinct nonempty core. Split at every transition which removes and adds jobs together. Within a part the only possible successive strict inclusions are **up then down**. Two increases from a first core would leave it in the intersection of the first and third windows, whose length is at most the first core size since the left end moved twice. Two decreases give the reverse contradiction. Down then up would leave the middle core in the middle window minus at least one site at each end. All contradict positive slack. Thus each part has at most three sets. A part with one, two or three sets spends at least two, three or four entries and exits respectively, counting one incoming and one outgoing event even at changes of part. The total is at most $2d$, giving $\lfloor3d/2\rfloor$ nonempty sets.

For slack one use widely separated jobs of length two. For slack two use separated clusters of two adjacent disjoint jobs of length two, with one lone job if needed. Each cluster contributes both singletons and their pair. For $r\ge3$ use length $r-1$ jobs starting three sites apart. Extending an individual job by one site on each side gives a maximal window. The hull of each consecutive pair is also maximal. Indeed a window containing $s\ge2$ of these jobs needs length at least $r-1+3(s-1)$, exceeding the permitted $r+s$ as soon as $s>2$. Leave empty space at the ends in each construction.

With two movers and $k\ge1$ the sharp worst case is $k+2$. Use a fixed singleton, $k-1$ adjacent disjoint length-two jobs and a spare site, with $m\ge k+2$. With three movers the sharp worst case for $k\ge1$ is $3(k+1)+\lfloor3k/2\rfloor+1$, attained by the slack-two clusters without a tight job. In general $2^u-u-1$ is unavoidable for feasible $F$ and $O((k+1)2^u)$ always suffices. Widely separated length-two jobs attain $(k+1)(2^u-u-1)$ for $u\ge2$ with enough sites.

[Direct verification](../artifacts/campaign54/movers.json) solves a separate minimum hitting set on the failed named tests in 5,251 cases through five sites. Across 2,301,233 placements, 1,012,656 fail. It also checks the disjoint private demands, the two-mover examples through 24 fixed jobs and the sharp individual layers through slack eleven.


## Smallest sufficient message at a legal cut

Take any contiguous subword of $t$ jobs. Outside it $f=n-t$ arbitrary jobs remain. They may occur on either side. Use one rejecting state if the subword is infeasible, possible from $t=2$. For a feasible subword put
$$
v(I)=\min\left(f,\min_{J\supseteq I}s(J)\right)
$$
on nonempty intervals and set $v(\varnothing)=0$. This is exactly the contextual equivalence of [the counted cuts](campaign54_centroid.md). A continuation is feasible precisely when every interval contains at most $v(I)$ of its jobs. Necessity follows on all supersets and sufficiency follows from Hall's test on each interval. To distinguish different entries give $r$ new jobs exactly $I$ and the remaining $f-r$ the whole line. The threshold is $r\le v(I)$, since the total fits. The rejecting state is distinguished by full-line fillers. This is a fixed-width, deterministic, zero-error count with public lengths.

**Several messages at once.** For $h$ disjoint groups of total size $t$ with profiles $v_i$, reject if any child rejects. For $|J|\le n$ put
$$
D(J)=\sum_i v_i(J)-(h-1)|J|.
$$
Reject if any $D$ is negative. Otherwise the joined entry at $I$ is the minimum of $n-t$ and $D(J)$ over $I\subseteq J$, $|J|\le n$. Windows longer than $n$ cannot lower this cap.

Indeed $D$ is bounded above by the actual union slack. If any child $i$ used its cap $n-t_i$, the other children give at least $|J|-t_j$ each, so $D\ge n-t$. Otherwise let $K_i\supseteq J$ realize the child minima. Their union $K$ is an interval with $|K|\le\sum_i |K_i|-(h-1)|J|$. Its actual slack is at most $D(J)$. The two inequalities prove the rule, including for partial joins. This gives a direct multi-input operation without giving fictitious jobs to the children.

### A partition on one more vertex

The entries $v$ are monotone and increase by at most one per added site. To see the second assertion extend an old minimizing window by the new site if necessary. On intersecting or adjacent intervals $v$ is submodular. Before capping, take minimizing supersets and apply submodularity of slack to their union and intersection, using zero on the empty set. Monotonicity then permits truncation.

Write $w(I)=|I|-v(I)$. Take its mixed difference
$$
p_{ij}=w([i,j])-w([i+1,j])-w([i,j-1])+w([i+1,j-1])
$$
for $1\le i\le j\le m$, with zero on empty intervals. The entries are nonnegative by submodularity of $v$ and by the singleton bound. Telescoping gives at most one per row and column, exactly $m-f$ in total. Thus we have nonattacking rooks on a triangle. Draw $i\to j+1$ for each occupied cell. The components are increasing chains, the consecutive occurrences of the blocks of a partition on $M=m+1$ vertices with $K=f+1$ blocks. Conversely any such partition gives monotone slack by putting one job $[i,j]$ on each arc. On $[i,j]$ the number of arcs with both endpoints among $i,\ldots,j+1$ equals the number of vertices there minus the number of different blocks. Consequently $v([i,j])$ counts **different blocks minus one**.

**Which partitions occur with spare sites?** Call an arc saturated when all other blocks occur between its endpoints. This is exactly $v([i,j])=f$. A genuine $t$-job message requires and suffices to have at least $\delta=m-n$ saturated arcs. Removing any $\delta$ such jobs leaves $t$ and changes slack only where the cap was already attained. Conversely, first normalize with cap $m-t$ instead. This gives exactly $t$ rooks. The mixed differences on windows with $v<f$ survive clipping unchanged, so at most $t$ of the $m-f$ rooks can be unsaturated.

Let $S$ denote Stirling numbers of the second kind. The exact **live** alphabet size is the sum of coefficients in degrees $\ge\delta$ of
$$
\sum_{s=K}^M S(s-1,K-1)(K-1+z)^{M-s}.
$$
Order block names by first occurrence and let $s$ be the last introduction. Before it a return cannot be saturated. Afterwards the unique saturated choice is the least recently seen block. This also handles $K=1$. At capacity the count is $S(m+1,f+1)$. [The encoder](fiftyfour/hallcut.py) uses these suffix counts to rank or unrank a message. The full count $B_t$ adds $\mathbf1_{t\ge2}$ and the exact fixed width is $b_t=\lceil\log_2 B_t\rceil$.

[Checks](../artifacts/campaign54/hallcut.json) include 21,847 raw subwords as multisets and 335,739 direct scheduling decisions through five sites, with equality of responses in both directions. They also test 27,713 binary and 280,890 ternary joins, and the codes and representatives through seven sites.

### Insertion with exactly the changed rows written

On inserting $E$ when $f>0$, reject if $v(E)=0$. Otherwise
$$
v'(I)=\min(v(I),v(\operatorname{hull}(I\cup E))-1).
$$
A containing window either pays the new job or does not, and the new cap $f-1$ is automatic. In particular $w$ increases by one exactly when $I$ and its hull have the same set of block names on the enlarged vertex intervals. These fired windows form an upper ideal. For inclusion $I\subseteq I'$ any vertices added to $I'$ by hulling with $E$ are among the vertices added to $I$.

List the minimal fired windows $[i_1,j_1],\ldots,[i_r,j_r]$ in increasing order of both ends. Their indicator on supersets sums to the ideal indicator after subtracting the indicators for hulls $[i_a,j_{a+1}]$ of consecutive pairs. Indeed the minima in any one window form a consecutive run. Mixed differences therefore insert the $r$ minima as rooks and delete precisely those $r-1$ hulls. The old row $i_r$ and first column $j_1$ must have been free by nonattack of the result.

[The in-place algorithm](fiftyfour/_hall.py) scans for the first fired $[1,j]$, advances the left end as far as possible, overwrites that row with $j$ and follows its old endpoint to the next right cut, stopping on an empty row. Both old and new endpoints of earlier changes lie at or below each current right cut. All rank tests still see the old values. This uses exactly $r$ row writes, $O(m)$ rank tests, and $O(m^2)$ elementary probes by direct summation. A row image costs $m\lceil\log_2(m+1)\rceil$ bits plus an absorbing failure flag and logarithmic working registers. Alternating two blocks force all $m$ rows for any last insertion. The order can matter even for two sites. Inserting $[1,2],[1,1]$ costs three writes, reversing them costs two.

[The partition census](../artifacts/campaign54/rookchain.json) through eight sites exercises 848,783 accepted updates and 50,398 rejections. At eight sites 36 updates require all eight writes. Direct comparisons include every cell through six sites, both insertion orders through five and direct reconstruction through four.

## When does a smaller message lower the operating peak?

Take contiguous cuts, a fixed public plan and complete one operand before beginning the next. Keep every input until the output is present. A literal interval costs $b=\lceil\log_2\binom{m+1}2\rceil$ bits. Lookups have a separate public store. A left-to-right stream peaks at $\max_{0\le i<n}(b_i+b+b_{i+1})$. When both children send their own minimal codes, including re-encoding a leaf, the exact binary optimum satisfies
$$
P_1=b+b_1,\qquad P_t=\min_{1\le i<t}
\max\{P_i,b_i+P_{t-i},b_i+b_{t-i}+b_t\}.
$$
The three terms charge the first subtree, second with retained first message, and simultaneous merge. The root term at each fixed $i$ prices the chosen cut. Count either evaluation order by symmetry. A variable interior cut sent once costs $\lceil\log_2(n-1)\rceil$ more bits for its address, plus an order bit if required. Direct logical tables with dense ranks cost $B_i B_j b_{i+j}$ per distinct unordered join type and $\binom{m+1}2 b_1$ for leaf conversion. A literal stream costs $\binom{m+1}2\sum_{i<n} B_i b_{i+1}$ stored bits. These count packed output data. Address circuitry, code construction and time are separate. At two sites the extra leaf copy makes a binary tree more expensive than reading a literal directly.

At $m=n=12$ the widths from zero through twelve jobs are $0,7,12,16,19,21,23,24,23,22,18,12,1$. At the central cut the pair costs 46 bits and its build peaks at 74. At the end cut the pair costs 19. Building the eleven first peaks at 54, building the singleton first at 61. The ten-first plan also peaks at 54 but the displayed tie choice installs 360,808,330,564 logical table bits against 48,165,336,960 for the stream. [The price census](../artifacts/campaign54/hallprice.json) checks 900 pairs $2\le n\le41$, $n\le m\le2n$. In every case an orientation of a minimum-sum cut attains the best binary peak.

**An asymptotic separation.** For $n\le m=O(n)$ and any fixed fan-in limit $q\ge2$, the optimal peak in this model is
$$
\left(\frac1{1-2^{-q}}+o(1)\right)n\log_2 n.
$$
The stream has leading coefficient two. To see this, $b_i\le i\log_2 n+O(n)$ uniformly by counting unordered literal inputs with repetition, at most $\binom{\binom{m+1}2+i-1}{i}$ plus one. Conversely $b_i\ge i\log_2(n-i+1)$ by introducing all $n-i+1$ blocks first, taking any $i$ returns and appending $\delta$ saturated returns. These give $b_i=i\log_2 n+o(n\log n)$ uniformly through $i\le n-n/\log n$. This already gives the stream limit.

For a tree, descend to a node larger than that threshold whose children are all at most the threshold. In computation order let the child sizes divided by $n$ be $x_i$, with partial sums $S_i$. A child of nonvanishing proportion must at its last step hold inputs totaling at least its output width up to rounding, by the message lower bound. Equivalently apply the uniform estimate to its children as well. If the peak divided by $n\log_2 n$ is $C$, then $S_{i-1}+2x_i\le C+o(1)$, including vanishing sizes. Thus $S_q\le(1-2^{-q})C+o(1)$ after padding by zeros, yet $S_q=1-o(1)$. Conversely take consecutive streamed blocks of sizes proportional to $1/2,1/4,\ldots,1/2^q$ in decreasing order, then join all at once. This attains the bound even charging for leaf conversions. It is an operating register result under the stated tariff. Such a final table may be enormous. Destructive updates, external memory or alternative architectures need separate bounds.

[Exact Stirling prices](../artifacts/campaign54/fanout.json) compare all binary plans to a single final join of at most $q$ literal streams. Equal numbers of jobs and sites first give a binary improvement over a stream at 165. Two literal blocks first improve at 217, three at 65. At 4,096 the stream needs 66,310 bits. A full binary plan needs 62,971. The last join of two through five streams gives 63,085, 58,360, 56,180 and 55,186. The program checks every size through 256 and nine larger sizes through 4,096. This gives a controlled example for the tree chart. A cut minimizing information need not specify an efficient order or an affordable installed table.

