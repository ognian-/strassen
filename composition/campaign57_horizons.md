# LVII · Which observation can still change a decision?

[Assignments](campaign57_plan.md) · [Earlier contexts](campaign56.md) · [GLₙ comparison](campaign57_gln.md)

The [Geometry of Context proposal](context/README.md) suggests a test in each direction. Keep the underlying population or law, change the rights to observe, and ask whether an old witness still works. Then use the obstruction to choose a different observation or intervention in the original problem.

## Choices to test

The mixed-purchase, diameter-five, turnover and late rank tests are exploratory. Their witnesses guided the proof. For the other panels I used the following predictions before computing the new comparisons.

* A single advice record for horizons 64 and 128 should cost more messages than either alone. With two denied arrivals I expect fewer messages on each horizon in isolation, as with one denial. Before fitting a replacement, test the frozen 128-profile catalogues on the next 128 windows at offset 40960. Predict more than half of those windows still have an optimal stored plan at horizon 128 with no denial. Keep date-specific counts and let an additional public date compete with a transmitted bit.
* If the old quota at every layer is one, fixing the last quota at three might still permit a growing provisional debt. Let two blocked edges survive one swap as a separate intervention. Check actual nested eligibility as well as equality of total supply on the example with real releases.
* For the twenty triple coordinates I expect the integral price of an intersection test to change with the supplied directions even when their number is fixed. Look for an extremal discrepancy with the dual projection and test a positive realization separately.
* On two moving loops try to destroy a common section while preserving both unmarked spectra. Use the resulting fixed spaces to select the first useful intervals. On angular readings vary the centre on the very same labels, preserving the side and radius as public observations wherever they agree.
* At two erased dates, allowing joint laws can save travel. I expect at least one of the purchased joint observations of the six-unit route still to be necessary for a sharp physical price. Compare it with the best schedules of individual histograms, even when the latter can repeat. Test the reverse intervention by changing the timing of the loss.


## Purchases on the actual receipt graph

Keep the initial crossing, fees, arbitrary nonterminal receipts and terminal delivery of the [mixed example](campaign56_mixedlegs.md). The observation is the smallest winning mask at any possible end of the list, or the whole set of winners. A separate flag can request the minimum inventory. The initial site after crossing is 3. Here and below a deterministic state has to answer **all continuations**.

The entire alphabet of one-leg savings consists of zero, the six units
\[
           A,\ B,\ C,\ AC,\ ABC,\ X,
\]
and the two sums $A+C,A+B$. A unit labelled by a set pays one if the mask contains that set, reduced to $1-e$ if the set requires B. The last unit $X$ pays one with A, else $1-e$ with B, else zero. To check the rule on all eight masks the [replay](fiftyseven/horizons_purchases.py) rebuilds the native graph and checks both endpoints of $0\le e\le1$. Positive costs permit at most one use of the directed B on a shortest path. Thus each distance is the minimum of an integer and an integer plus $e$, giving the whole interpolation. At $e=1$ the native two-step path replaces B. Initial fees are always $(2,1,1)$. Delivery and consecutive repetitions give no unit.

Take $e=1/N$ with integer $N\ge2$. Cap the first five counters at
\[
       3,\quad\lfloor N/(N-1)\rfloor+1,\quad 2,\quad4,
           \quad\lfloor4N/(N-1)\rfloor+1.
\]
At its cap a unit pays strictly more than all fees for its set, hence adding that set strictly improves every deficient mask even on any extension. Cap $X$ at $2N+1$, since adding A to a deficient set then earns more than two even in the presence of B. At zero toll use the limits of the first five caps and three for $X$. With three substitutes at least one of A or B is necessarily purchased and all such masks receive the same increment.

### The exact law and why it eventually becomes affine

The entries in [the ledger](../artifacts/campaign57/horizons.json) report additive classes, physical state count and additional states when also reporting inventory, in that order. The following recurrence is exact even at an exceptional small $N$. Put the decision in each cell of the capped six-dimensional array. Successively along each axis replace each cell by the identity of the infinite sequence of values from it to the right, with the cap repeated forever. Intern a sequence by its head and tail, suppressing a head equal to a constant tail. Induction on the axes shows that two cells now agree exactly when **every** additive extension has the same decision. For each resulting class count distinct rows of successor classes as the last receipt varies, and sum those counts.

Site 6 has zero savings on both incoming and outgoing legs. Each of the six units occurs alone on some leg. Via 6 one may independently pump each counter and arrive at any chosen last receipt. Thus different additive classes separate after a reset, and different successor rows in a class separate on a receipt followed by a reset. Identical rows and decisions have identical futures because the new last site is public. For one inventory kind only C can accrue. Site 2 is a neutral hub on those sites and the C unit occurs there in that restricted graph. Its restricted distances agree with the original on every affordable leg. Visiting either other order forces the second kind either immediately or at delivery, verified for every mask. For the flag therefore add the row counts on one-kind **last sites** in the three C-only classes, retaining all possible next requests. Merely limiting the physical inventory to one makes the decision independent of the toll. Two kinds already allow the arbitrarily small switches of LVI.

Here is a finite stopping rule for the law. For $N\ge 6$ the first five capped counts $q=(a,b,c,h,j)$ have fixed ranges ending at $(3,2,2,4,5)$. Write $x$ for the last count without a cap. At $x\ge2$ an optimal mask can no longer omit both A and B for $N>2$. Subtract $x$ from every score. Within the A group take the lexicographic maximum of the intercept and toll coefficient
\[
        (a-2,0),\quad(a+b-3,-b),\quad(a+h+c-3,0),
                       \quad(a+b+c+h+j-4,-b-j).
\]
Above $N=7$ this gives the exact within-group comparison, with ties retained. Call that pair $(v,w)$. The best B without A scores $b-1+\max(0,c-1)-(b+x)/N$. Its crossing is at $x=zN+r$, with $z=b-1+\max(0,c-1)-v$, $r=-b-w$. For negative $z$ there is no nonnegative crossing at large $N$. Direct substitution over 1,080 tuples gives nonnegative slopes and offsets in the following ranges.
\[
          z=0,\ -1\le r\le3,\qquad
          z=1,\ -1\le r\le2,\qquad
          z=2,\ -1\le r\le0 .
\]
At $x=0,1$ the integer comparisons stabilize above $N=8$. Thus all output changes, including departure from an exact tie, occur among
\[
     0,1,2,3,4,\quad N-1,N,N+1,N+2,N+3,\quad 2N-1,2N,2N+1.
\]

For each $q$ form the sequence indexed by $x$ whose value is the whole decision table for all future additions to $q$. Each distinct suffix is one additive class. Its runs start at a subset of the displayed points. Two suffixes agree exactly when their first values agree, their remaining first durations agree and all subsequent runs agree. Partition the starting positions at the displayed points **and their predecessors**. On each interval the equality pattern between any successors at $x$ and $x+1$ is constant, since comparison of remaining durations cancels $x$. This fixes the weight in receipt rows. For each possible initial table and subsequent runs, the remaining finite durations range over unions of integer intervals. A segment $[l,r)$ within a run ending at $u$ contributes $[u-r+1,u-l+1)$. All endpoint comparisons stabilize by $N=14$ since the offsets of the split points are in $[-2,4]$, and differences of two such differences have magnitude at most twelve. Equal signatures have equal weights by the extension property. Constant tails contribute one class each. Consequently the weighted class count is affine from 14 on. Two evaluations suffice and the evaluations at 16 and 20 serve as controls.

There is a different answer if one limits the **number of licenses** instead of the number of inventory kinds. With one available purchase the state count is unbounded even for fixed $N$. Use prefixes of $k(N-1)$ isolated A receipts in units, choosing $k$ so A is profitable. Append $kN$ isolated B units. B wins by one, while a longer prefix with $k$ increased by two or more still selects A. For two purchases first supply arbitrarily many C-only units to force C. In these witnesses C must dominate the competing **individual** net gains on the compared finite lists. One can give both histories their C units in a common suffix after choosing the two prefixes. This yields infinitely many distinguishable states in both cases.

Summing the class weights gives the following **minimum numbers of physical states**. Add 75 to either column for the minimum-inventory flag.

| Toll | Smallest winner | All ties |
|---|---:|---:|
| Zero | 4,423 | 4,423 |
| $1/2$ | 9,106 | 9,106 |
| $1/3$ | 6,931 | 7,066 |
| $1/4$ | 7,627 | 7,790 |
| $1/5$ | 8,615 | 8,748 |
| $1/N$ for $N\ge6$ | $1106N+3055$ | $1134N+3018$ |

The direct small evaluations include $6\le N<14$. For example at $N=14$ there are 641 and 654 additive classes, expanding to 18,539 and 18,894 physical states. The computational distinction between a tied mask and one chosen mask is itself unbounded in the small positive toll limit.

### A smaller geometric control

Use undirected unit edges between consecutive symbols in each of
`a1b b2c cd d3e a4567e xb x8d c9y ey 12 14` and directed unit shortcuts $bc,de,ab$ in mask order. The native diameter is five and each shortcut spans two steps. The eight distances in mask order are $(5,5,5,5,5,5,5,4)$ from a to e and $(5,4,4,4,5,4,4,4)$ from x to y. Thus the [diameter-four obstruction](campaign56_mixedlegs.md#why-the-coupled-test-cannot-duplicate-the-phenomenon) is sharp for this conjunction of an all-three saving and an overlapping pair of substitutes. This graph alone says nothing about which moves of the original system admit it.


## Adversarial retirement

Retain the [twelve names](campaign56_retained.md), the nine initial slot orders and then their first three again, two remaining withdrawals and at least two uses per name. Priority changes cost adjacent swaps. A replacement has a fresh choice of any shortest physical prefix and pays from the retiring priority. First ask for every name to be active at issue. Then let an adversary choose which one leaves, and require the best response for **every** possible outgoing name. The two ordered conventions now differ.

| Policy | Least issue price | Least worst replacement at that price | Guaranteed active after replacement |
|---|---:|---:|---:|
| Seed first, require two survivors | impossible | impossible | at most one |
| Seed first, require one survivor | 50 | 0 | 1 |
| Middle first, require two survivors | 30 | 2 | 2 |
| Middle first, cap every replacement at one and require two survivors | 33 | 1 | 2 |

Deletion alone always guarantees one active name and can never guarantee two on a twelve-name issue. There is also no protection of two with a zero replacement tariff. At the second withdrawal the remaining allowance is zero and no name can be active, irrespective of replacement. The bill for maintaining the maximum possible count there is zero.

### A necessary test at all twelve choices

By [the private-family bound](campaign56_retained.md#why-twelve-forces-six-pairs) the names occur in six disjoint pairs, with every transversal private. Choose a transversal $F$ maximizing the size of its union $U$ of clauses hit. Let $P_i$ be its six private parts. The mate of representative $i$ has to hit $P_i$ and leave some clause of each other private part untouched. If it covers all of $P_i$, it adds **no clause** outside $U$, since otherwise swapping it into $F$ would increase the union. Hence in an intact pair a singleton after deleting a mate elsewhere is possible only at a split index, where a possible mate misses some of its own private part. This maximality step matters when the possible singleton is itself outside the chosen transversal.

At most one index admits a split. Demand retirement of its mate if it exists, otherwise of any mate. Only the broken pair survivor can then be active. To add a second active name a necessary condition on the replacement mask $x$ is
\[
                        x\setminus U\ne\varnothing,\qquad P_i\setminus x\ne\varnothing.
\]
Use all 1,188 masks, retaining the actual agenda indices inducing each mask. The [calculation](fiftyseven/horizons_purchases.py) uses the complete 50 and 152 private profiles whose enumeration and multiplicities were checked in LVI. Each row gives the possible agendas for mates, including the transversal members themselves. An index is bad if no replacement satisfies the necessary condition. When a bad index and a split index both exist, they coincide.

| Order | Six agenda sets, singleton braces suppressed | Profiles | Bad | Minimum issue lower bound |
|---|---|---:|---:|---:|
| Seed first | $17,18,\{19,24\},20,20,26$ | 50 | 50 | 50 |
| Middle first | $1,\{5,13,15\},\{5,13,15\},\{11,21\},17,24$ | 68 | 0 | 36 |
| Middle first | $7,11,19,24,24,\{25,26\}$ | 34 | 0 | 30 |
| Middle first | $17,18,\{19,24\},20,20,26$ | 50 | 16 | 50 |

In every profile there is at least one permissible adversarial choice with **no** replacement agenda in its own set, as recorded under `forced`. This excludes cost zero for the two-survivor target. For comparison the old split schedule has only one active after deleting slot 9 or 11. In seed-first order its best immediate replacement still yields only one there, at zero swaps. In middle-first order it can restore two there at three swaps. Its other ten best replacements keep two and cost at most two swaps. In seed-first order a simpler rule guarantees one everywhere at zero turnover cost. Reissue the same priority with middle 2 and seed 1. The [control](../test_composition57_horizons.py) checks all twelve resulting sets of singleton hits. The ledger reports the maximum count at each retirement and then the minimum cost for that count.

### The two sharp installation prices

In the middle-first 68 profiles one of the $\{5,13,15\}$ slots needs at least three swaps even in the union of possible responses. In the 34 profiles no split is possible. Any representative can be put in the mate role while retaining maximum union, since every actual mate covers its own private part and lies in the union. The support family stays the same since the other rows cannot contain the same issued agenda list. The necessary test must therefore hold for **each** issued priority. Across these profiles the minimum replacement charges in the union of possible responses are

| Agenda | Raw priority numbers and respective costs |
|---|---|
| 7 | 27 at 1 |
| 11 | 28 at 2, 29 at 1 |
| 19 | 34 at 1, 58 at 2 |
| 24 | 44 at 1 |
| 25 | 41 at 3, 83 at 4 |
| 26 | 45 at 1, 47 at 2 |

Assign each pair two slots. At each step and occupancy retain the cheapest prefix over the permitted priorities, then bound each prefix by its minimum plus a common excess and find the smallest excess permitting a terminal optimum. These are lower bounds because the agenda filters allow more choices than an actual joint assignment. The last row of the previous table cannot improve the prefix prices, by the [50-swap calculation](campaign56_retained.md#exact-price-and-a-small-physical-realization).

| Cap | Successive extendible prefix minima | Least maximum excess at a final optimum |
|---|---|---:|
| 1 | 3, 5, 8, 12, 14, 17, 18, 19, 21, 25, 29, 33 | 1 |
| 2 | 2, 4, 7, 11, 13, 16, 17, 18, 19, 22, 26, 30 | 2 |

Both bounds are attained by the doubled six letters in agenda, middle, seed order
\[
 (7,2,1), (11,2,1), (19,2,1), (24,4,1), (24,2,9), (26,2,1).
\]
In particular at cap one the raw priority sequence is
$27,29,44,29,34,44,44,45,45,44,27,34$. Each of $27,29,34,44,45$ respectively turns into $29,27,44,42,44$, with middle $10,10,10,2,10$ and seed 1. Every turn costs exactly one, leaves two active and uses **one additional priority, 42**, across the whole policy. A new priority is necessary since at agenda 24 none of the installed agendas satisfies the necessary condition. All twelve prefix counts, both sets of edits and actual surviving names are in the ledger. The issue at 30 minimizes the sum of issue plus worst single replacement as well, at 32.

## Quotas, eligibility and temporal repair

Keep the [permutation metric and two initiation rules](campaign56_latedebt.md). A layer is the first differing ternary digit, counting from the least significant digit starting at zero. Agreement through $d$ digits is blocked. Require one early edge per layer and three in the final assignment. Retain all the old lower floors after every swap. The following construction gives an unbounded price for checking legality on the way, **at fixed quotas**.

Choose $q\ge2$ and $b\ge2$ with $3^{b-1}\ge q$. Put $d=b+2q$. For $0\le i<b$ take one early and two late copies of $(0,3^i)$. In group $j$ starting at zero use $c=3j+1$, $m=3^{b+2j}$. In local coordinates $a\mapsto c+ma$ use
\[
           X=(8,8\mid7,7,2,2),\qquad
           Y=(7,5\mid0,0,2,2).
\]
The bar separates early from late. Give all actual starts distinct positive lifts by adding distinct multiples of $3^d$. Pair within the early and late sets initially. The [witness generator](fiftyseven/horizons_levels.py) makes the lifts, initial assignments and swaps explicit.

Every early optimum uses every layer once. Each low zero on the left must differ in the first $b$ digits from every possible destination. They use up the lower layers, both at the early and at the final quota, so the remaining assignments respect groups at these dates. In a group at the final date, exactly the three destinations $5,2,2$ can receive the upper layer. Both 2s must get 8s. The left 7s must receive 0s, leaving the left 2s with both early destinations.

Thus in the relative permutation no two of the $2q$ group-early positions are consecutive in a cycle. Every cycle of length $l\ge3$ costs $l-1$ swaps, at least $3/2$ per such early position. A two-cycle involving one of them costs only one but requires an initially blocked late $2\to2$ in its group. With $h$ initial blocks the endpoint distance is at least $\max(2q,\lceil3q-h/2\rceil)$. Allow $B\ge0$ blocked edges after each swap under provisional initiation. Then $h\le B+1$ suffices for the lower bound. If $h=B+2$, the first swap has to be between two late blocked positions, so its result is itself a possible initial filling and the same lower bound applies.

Use $h=2\min(q,\lfloor(B+1)/2\rfloor)$ blocked late positions and repair each against its assigned early position first. List one 2 slot from each group in order, then the second slot from each group. Take the first $h$ as blocked. Pair the remainder consecutively across different groups, transposing the two initial 2 destinations within each such pair. Swap each of the two late positions with the early position in the other group that requires its current destination. Then exchange the two displaced early destinations between the late positions. The 7s on the left always take 0s, providing two lower edges. Each helper 8 about to give up a 5 gains an upper edge in the same step. All old floors hold. Therefore
\[
   \text{unrestricted endpoint}=2q,\qquad
   \text{strict}=3q,\qquad
   \text{provisional at }B=3q-\min(q,\lfloor(B+1)/2\rfloor).
\]
Two temporary blocked edges buy just one swap, as does one. This realization uses separate excess capacity above the old layer floors, without an upper ceiling before the final date.

### Two active cells on the physical tape

Use the positive depth-twelve [release experiment](campaign56_onecell.md) and now vary both cells 23 and 53 modulo 81, retaining the actual plan for the remaining cells. At each installation fill from the free pool with the nominated priority and earliest or latest physical time, discarding the trial if it falls short. In that case choose a minimum-change reassignment using all eight dated role groups, preserving every earlier group size. The [calculation](fiftyseven/horizons_levels.py) repeats the actual $3x+1$ and halving tape from $6i+3$ up to the stated deadlines and checks every assignment for eligibility. Let $c_x(j)$ be the old-write charge of assigning index $x$ to group $j$. For group sizes $n_j$ including free, the dual comparison is
\[
   \text{writes}\ \ge\ \sum_j p_jn_j+\sum_x\min_{j\ {\rm eligible}}(c_x(j)-p_j).
\]
The reported costs attain this expression. The two cells are disjoint, so their minima add at each stage. The computation compares six specified installation orders, both role priorities and both sorting rules, with the original deadlines of each request kept.

For latest first and role 1 before role 0 the common charges are as follows. A reservation carries an already selected change across **one** installation boundary, repaid before assigning the next batch.

| Requests | Cell 23 | Cell 53 | Peak with 0, 1, 2 shared reserved places |
|---|---|---|---|
|1234|0,0,0,0|0,0,4,0|4, 3, 2|
|1243|0,0,0,10|0,0,0,24|34, 34, 34|
|1324|0,0,15,0|0,0,16,0|31, 30, 29|
|1342|0,0,0,15|0,0,0,16|31, 31, 31|
|2134|0,13,0,0|0,10,4,0|23, 22, 21|
|4321|0,0,0,69|0,0,0,117|186, 186, 186|

The old 117 despite zero separate shortages prompts a stricter question at three releases. Issue 1,3,2. In cell 53 both new roles have enough eligible free indices separately. Filling role 1 leaves 16 missing on role 0. In cell 23 the first role is already 15 short. In both cells moving exactly the required number from group 4 to 3 attains the bound. Thus the new cell **does not** repeat the zero-shortage obstruction. At 4,3,2,1 it has a shortage of 35 for 69 changes. At 1,3,2 switching to priority zero first while keeping latest gives 195 and 188, with the second cell still showing zero individual shortages. A change of priority alone does not remove this defect. The reserved peak 29 with a fourth empty release available would be 31 if stopping after the third, despite the identical movements to date.

For an explicit joint tariff let one unit of peak writes cost one, each of two reserved places cost $u$ and one independent trit read cost $v$. On the 1324 schedule the minimum write bill is $31-2(1-u)_+$. On 1342 it is 31 for all $u\ge0$. Separately the [two readback lifts](campaign55_debt.md) give 4,902 versus 4,792 and 13,434 versus 13,108 answers under fixed triplication versus a reserved disagreement read. With one such independent reservation priced at $w$, add $\min(4902v,4792v+w)$ or $\min(13434v,13108v+w)$ respectively. These give distinct breakpoints $u=1$ and $w=110v$ or $326v$ for these services. A trit repair cannot substitute for a displaced eligible index. These are endpoint assignments in a finite visit experiment. There is no conjecture about infinite trajectories or optimal play with arbitrary foreknowledge.

## Repeated full labels and a common observation

The [LVI return equations](campaign56_returns.md) classify the lossless single deletions. The following gives **exact losses** in a family where the invertible short label is shared by every pair and the choice of a pair basis matters. Work over a field with nonzero parameters $t_i$. Use the ordinary seven products separately on each pair, making the local change
\[
       X'=D_iXD_i^{-1},\qquad Y'=D_iY,\qquad
       Z=D_i^{-1}Z',\qquad D_i=\operatorname{diag}(t_i,1).
\]
Mix the pair index by an invertible $S$ on outputs and $S^{-1}$ on inputs. Put $P=S\operatorname{diag}(t_i)S^{-1}$ and $Q=P^{-1}$. Write $E_t$ for its spectral projectors **grouped by equal value**. A retained coordinate set $K$ has size $k$ and complement $D$. Compute
\[
 r=\sum_t\operatorname{rank}(E_t)_{KK},\qquad
 e=\operatorname{rank}(P_{KD}Q_{DK}).
\]
The exact number of products after grouping proportional short labels and refactoring their long matrices is
\[
                         7k+4(r-k)+3e.
\]
To see this, four of the seven short readings are the rescaled versions of $c+d,a+b,c-a,b-d$ on the entries $a,b,c,d$ of $X$. Their different supports distinguish the four families and each ratio distinguishes $t$. Each corresponding long matrix restricts to a nonzero rank-one factor tensored with $(E_t)_{KK}$. The three common readings are $a+d,a,d$. Up to row and column signs, order and padding each long matrix restricts to
\[
             \begin{pmatrix} I&Q_{KK}\\ P_{KK}&I\end{pmatrix}.
\]
It has rank $k+e$ by elimination and $PQ=I$. Also $k\le r$ since the projectors sum to identity, and $e\le r-k$ by factoring the displayed block through the sum of restricted projector ranks, using $P=\sum tE_t$ and $Q=\sum t^{-1}E_t$.

For one missing position $i$, either its row or column is an eigendirection of $P$ exactly when $e=0$. In that case the same row or column is pure in every $E_t$, by polynomial interpolation, and the compressed projectors are complementary. This gives $r=k$. Otherwise $e=1$ and $r=k+1$ since $r$ cannot exceed the sum of the original ranks. Thus **each single deletion pays either zero or seven extra products**. With distinct $t_i$ the criterion becomes a singleton row or column of $S$ at that index. With repeated ratios the entire eigenspace can supply the direction. Every sum of subspaces within these eigenspaces is invariant under all the grouped coefficient matrices on the multiplicity leg, and conversely invariance under $P$ suffices by interpolation.

The [replay](fiftyseven/horizons_rank.py) directly expands the physical matrices, checks every coefficient of multiplication, and measures all seven restrictions in each of nine presentations. For $S$ upper unitriangular with just the first superdiagonal filled, distinct ratios $(1,2,3)$ lose seven extras on removing the middle pair. Changing them to $(1,1,3)$ makes the middle column pure in $P$ and restores the optimum there. Changing coordinates back to the eigenbasis always removes the fee, even without changing the ratios. This gives a reverse test for apparent obstructions to splitting in an unknown frame. The price concerns prescribed compression and regrouping, with no arbitrary new decomposition of the smaller tensor.

### One more rank question

Use the full [3,012 grade populations](campaign56_rankflag.md) on $2^{36}$ binary maps. A pass probe costs one and a rank may be used only after its pass. Permit at most **one binary question**, at any point, with any predicate on the ranks of one or two directions already passed. The best break-even prices are $5233/187489$ for one direction and $10289/187489$ for two. In particular at $1/20$ the joint question is useful even though all separately priced choices in LVI are above their last useful fee.

Here is the optimality argument. Before asking the question only the pass branch continues. For each probed set compute the cheapest order by appending a final probe to an optimal proper prefix and charging its entire surviving mass. For a chosen pair and each of its 16 rank cells, retain the cost of each possible remaining ordered sublist. Stop by rejecting immediately when the cell has no successful map, or by accepting after all tests on the sublist pass, provided that no failing map in the cell can pass them all. An illegal branch has infinite cost on that cell. For every two candidate branches send each cell to its cheaper branch. This is exactly optimization over all binary questions, including constant questions. Divide the savings over 71,823,655,907 by the mass paying the fee. The ledger records a predicate and its two paths on every orbit. Relabelling by invertible binary changes of three-bit basis suffices since the grade masses were checked on generating permutations. No such restriction is made on candidate sublists after the bit. The count excludes multiple joint questions and tariffs depending on the reply.


A winning test probes $2,3,4,5,1$ in this order. Ask whether **either** of the ranks at 2 and 3 is zero. On yes accept immediately. Otherwise probe 6, accepting after that pass. Reject on any failed probe. Each individual zero flag covers 5,233 maps on this branch, and 177 belong to both. The union $5233+5233-177=10289$ is precisely the gain. This returns the paid-flag comparison to the inclusion–exclusion problem. Counting the two private contributions independently overstates the tariff.

### Both ends against one exterior

For the edited multiplication family use the [LVI common exterior](campaign56_hubprice.md#exterior-accounting). A component with $n$ blocks and $e$ edits contributes its whole measured rank cost $c$ after fixing the exterior leaf eliminations. For product upper price $a$, intact price $b$, and center lower price $4a-b$, write $\delta=2b-6a$. From $D=7R+6k-24m$, $g=2(R+k)-7m$ the necessary test is
\[
 \sum_{\rm components}(c-bn+\delta e)
       \le (a-\delta)D+(7\delta-6a)g/2 .
\]
This follows by subtracting $bm-\delta k$ from $aR$. Use **one copy** of the right side for the whole union. All intact blocks and genuine one-deletion blocks outside it are already paid. The [panel](fiftyseven/horizons_rank.py) applies the three earlier averaged prices, all orientations of the two LV prices and all orientations of the additional LVI prices. It checks every price on all fifteen product labels, the intact block and all four surviving centers. The ledger reports the maximum signed violation with an index into the integer weights, so a positive value is a certificate of impossibility. Different weights need no common normalization for this sign test.

Using the [LIII encoding](campaign53_tradeoff.md#paths-and-cycles), here are all single-component representatives surviving these tests up to flips, transposition and cyclic relabelling. A lone loop on an original one belongs to the exterior. Only lengths one and two are in this census.

| $D,g$ | Wrong loop | One-edge path | Two-edge path | Two-cycle |
|---|---|---|---|---|
| 4,1 | 1, 3 | 0, 1, 3 | none | $(0,0)$ |
| 5,1 | 1, 3 | 0, 1, 3 | none | $(0,0),(1,4),(3,6)$ |
| 5,2 | 3 | 3 | none | none |

Thus **no path of two edges alone** can pay both ends, even at five. The reciprocal opposite pair $(3,3)$ fails every listed budget as a single component. A new constraint concerns a one-edge opposite path and a disjoint opposite loop. Normalize the path to 3. At four all four loop orientations $3,6,9,12$ fail, with violations $16,8,8,16$ respectively, although the two separate components both pass. At $(5,1)$ only 6 and 9 pass together, and at $(5,2)$ all fail. Two opposite single-edge paths also fail together at all three budgets and all four tested relative orientations. Passing these tests gives no common product list. The argument does not automatically exclude adding a third nontrivial component, since the oriented prices need not have nonnegative excess on it.

## Primegame advice before a choice of horizon

Keep [the LVI register game](campaign56_advice.md), two losses, relative dates and the origin and frozen saves. The sender sees a full profile. One advance message must support every disclosed horizon, first loss date, denial budget and denied set in the contract. The receiver lacks an absolute position and future cost table. The denial budget $w$ now allows two actual save dates to be unavailable. The null action at $t=h$ always remains.

Use the same cumulative priority tests $P_i$, the retained date $a=k[\,i\ge k\,]$ and $0\le i<h-1$. The charge for a replacement at $t\ge i$ is
\[
 P_i-P_a+
 \max\bigl\{\mathbf{1}_{t>i+1}(P_{t-1}-P_a),P_{h-1}-P_{\min(t,h-1)}\bigr\}.
\]
For each $i$ take the smaller of the null cost and the $(w+1)$st smallest actual cost, using infinity if absent. Maximize over $i$ to get the optimal worst cost of this profile. For each $i$ the acceptable dates under this ceiling form an interval $[l,u]$. If $u=h$ replace it by $h-1$ since $h-1$ is also acceptable. In **every other** case replace it by $u-w$.

These shortened intervals characterize compatibility exactly. In a group, if all null actions are acceptable, $h-1$ is a common point of the shortened intervals, and the null action alone suffices. Otherwise the smallest original upper endpoint is an actual date. The common interval needs $w+1$ actual dates in it, precisely the shortened test. This boundary matters when two dates can be denied on the penultimate turn. Stack the shortened intervals for every disclosed possibility. Pairwise intersection suffices for boxes. Thus a message is an independent set in the disjointness graph. For every reported optimum the [replay](fiftyseven/horizons_advice.py) supplies both a coloring and a clique of that cardinality. There is no assumption of perfection for other samples.

Use 128 consecutive disjoint windows of length 128 at each indicated offset. The horizons are the first $h$ steps with $k=h/2$ except $k=33$ at $h=64$. In each price tuple the denial budgets are zero, one, two, then a single message supporting all three budgets.

| Offset | Horizons 64 and 128 | Horizons 32, 64, 96 and 128 |
|---:|---|---|
|8192|63, 53, 3, 77|98, 96, 5, 105|
|24576|60, 54, 3, 68|88, 79, 5, 94|
|40960|59, 52, 3, 72|87, 79, 5, 92|

At 40960 the separate prices at 64 are 19, 15, 2 and the total priority charges are 33,720, 34,140, 42,067. At 128 they are 22, 21, 2 and 68,649, 68,999, 80,974. The earlier 128 catalogues without denials covered 70 and 85 of the 128 new windows at their own optimal ceilings, both above half. The lower message counts with two denials coincide with a large increase in replay cost. They give no Pareto improvement. The `by_date` arrays also give every price with a sender who is told the first loss date. These use exact interval stabbing by earliest right endpoint.

**Reverse intervention.** On the 64 and 128 pair with two denials, three messages are necessary at each offset. Give the receiver a public measurement at a single date $s$ before the decision. For every $1\le s\le128$ parity of $P_s$ still leaves a three-clique within a reply class on every sample. On the new sample the priority at $s$ itself, $P_s-P_{s-1}$, reduces the price to two at 57 of the dates. Among six tested elapsed counts $P_{96}$ removes the need to transmit any advice on this sample. Providing that count in advance is an additional service. A measurement only obtainable on reaching 96 does not give the same guarantee at early losses.

To send the three symbols on the [ten-bit physical chart](campaign57_wirebills.md#why-three-and-all-equality-cases), reserve directions 14 and 15 for independent binary messages and leave the other coordinates arbitrary. All rows except 7, 52, 8 and 53 see those coordinates only through $x_0+x_{14}+x_{15}$. The nuisance $x_0$ can keep that sum fixed on a three-clique. After a single lost address each bit must therefore retain a direct copy. The two duplicate pairs at 7 and 52, and 8 and 53, suffice and cost exactly four addresses. With a public priority reducing the price to two, one duplicate pair suffices and is necessary. This assignment fixes binary alphabets and nuisance freedom. Permitting an unrestricted integer in a single chart entry changes the problem.

## Two marked loops on a measured octonion module

The [one-loop calculation](campaign56_loopedge.md#a-fifth-turn-on-the-measured-module) gives a way to change the intersection without disturbing either spectral exponent. Retain the measure $t\,dv$ on $[0,1]$ and $\theta(v)=2\pi(2v-v^2)/5$. Use quaternion conjugation on **both** components of the octonion
\[
   (a,b)\longmapsto (uau^{-1},ubu^{-1}),\qquad
   u=\cos(\theta/2)+n\sin(\theta/2).
\]
This respects multiplication because conjugation is a quaternion automorphism commuting with quaternion conjugation. With axis $n=k$ the fixed space away from resonance is two copies of $\langle1,k\rangle$ and the moving space $B$ is two copies of $\langle i,j\rangle$. Keep the guarded set in the shared scalar direction, so the trace dimension $8t$ and its prescribed Hausdorff dimension remain unchanged. As in LVI a bounded edge map uses the whole pair of $L^2$ vertex domains, with bounded sections for multiplication.

Take two loops and require **the same** section fixed by both total holonomies. At each marked interval replace the angle by $2\pi/5$ and the axis by $i$ or $j$ independently. Use $I_1=[1/4,3/8]$, $I_2=I_1+d/16$ for $0\le d\le4$. With $a=|I_1\cap I_2|$ the common fixed sections valued in $B$ have trace dimension at lap $l$
\[
 \begin{cases}
 4ta & 5\mid l,\\
 2ta & 5\nmid l\text{ and identical marked axes},\\
 0 & \text{otherwise}.
 \end{cases}
\]
Indeed away from a simultaneous mark one of the moving actions still has no fixed direction there except at isolated points. Within both marks the two axis lines coincide, differ, or both actions are identities. Thus two intervals, one per loop with positive overlap, are necessary and sufficient for some common moving return under these permissions. For a nonmultiple of five the first failed shift is $d=2$ when the axes agree. At $d=0$ changing **only the first marked axis** can destroy all common moving returns on those laps.

Each separate positive spectral counting exponent in the LVI heat convention stays one off multiples of five and $1/2$ on the multiples. Both endpoints retain their previous orders, the changes are interior, and the frozen intervals contribute no small positive values in the limit at fixed lap. At multiples of five each individual kernel gains $4t/8$. The two choices of marked axis have identical individual spectra even before taking the exponent. The [fixed-space check](fiftyseven/horizons_geometry.py) uses a signed quarter turn about each axis with the same nonresonant fixed space, checks all 64 basis products, and sums intersection ranks on the exact common interval subdivision. It uses the identity for resonant pieces.

For a signed readout $\sqrt{2}\,\varphi(k,(i+j)/\sqrt2,n)$ the reply is $-1$ at $i$ and $1$ at $j$. Their product tells whether the two axes agree. One joint binary answer suffices and is necessary at positive overlap and a nonresonant lap. Two separate answers are necessary if each may only use its own independently chosen axis. This prediction concerns joint kernel dimension. It leaves the positive spectrum of the entire joined differential open.


## A hidden centre on the very same labels

The [angular recovery pilot](lvii_pilot/gln/square.md) concerns fixed centres. Keep the radius $r\ge2$ and side $s$ public, but hide whether the centre $c$ is 1 or 2. Keep the **same odd labels**. A field on the side has zero sum in each half-side and residue class modulo 30 in its own chart. At position $t$ the label and phase are
\[
  n=c+4r^2+(2s-3)r+t,\qquad
  T(t)=\left(\frac{r+\mathrm i t}{r-\mathrm i t}\right)^4,\qquad 1-r\le t\le r.
\]
At centre 1 take $t\equiv r\bmod2$, and the corresponding centre-2 position is exactly $t-1$. Neither move crosses a side. Thus the two populations agree on actual integer addresses and partition the available $2r$ angular slots. Ask for the minimum number of additional scalar linear readings of the **physical label field**, fixed before learning the centre, given all the $T$ moments.

Draw vertices $(c,[t\le0],t\bmod30)$ and one edge for each integer pair
\[
                    t>0,\qquad u=-r(r-t)/(r+t),
\]
using the centre at which each slot occurs. Keep parallel edges. The price is exactly the cycle rank of this graph. The centre-2 graph alone has no edges by the [norm parity argument](lvii_pilot/gln/square.md#which-addresses-coincide). At centre 1 alone use only edges internal to 1. Thus the **extra** price due to the missing centre equals the increase in cycle rank on adding the mixed edges.

Here is why the mixed price holds even for common physical readings. Compare fields in the two charts with one sign reversed, so their phase sums must add to zero. Within one side all moments determine the individual phase sums by Vandermonde. Nonzero entries consequently occur only in the pairs displayed above with opposite coefficients. Centring in each chart is zero oriented boundary on the cell graph, giving its cycle space.

Now map a pair to the edge of actual odd labels corresponding to its two slots. This second graph is a **forest**. Each label occurs at most once in each chart. An edge internal to 1 cannot belong to a cycle since on a cycle each vertex would use both chart occurrences and no edge is internal to 2. Orient mixed edges from chart 1 to chart 2. In chart-1 coordinates every mixed step takes $t$ to $m(t)+1$, where $m$ is the involution matching slots of equal phase. It is strictly increasing on each half. Apart from $r\mapsto1$, an alleged directed cycle must alternate signs, with zero grouped with the lower half. At the endpoint $r$ the next 1 has no partner for $r\ge2$ by the displayed divisibility condition. A step to zero from partner $-1$ also cannot continue around a mixed cycle since zero is paired with $r$, which belongs to chart 1. For all remaining consecutive steps $m(m(t)+1)+1>t$. This precludes a cycle.

Hence the signed difference on actual labels is injective on the edge amplitudes by leaf elimination. Its dimension equals the full cycle rank. Fewer common readings leave a pair of legal fields with identical observations and different answers. Conversely choose a spanning forest on the cells. For each chord take the sum of physical label values on one component cut out by removing that chord's edge from the label forest. On an ambiguity this returns the chord coefficient up to sign by cancellation, and the remaining coefficients follow by leaf elimination on the cells. This part is integral on the phase-sum kernel. There is no claim of an integral inverse to the original complex moment matrix. A zero field cannot identify a centre, even when the field itself is fully determined.

For every odd $k\ge1$ put $r=630k$. Take centre-1 slots $r/3,5r/7$ and their centre-2 partners $-r/2,-r/6$. The positive pair shares one residue and the negative pair shares another. Opposite unit values on each positive pair give the same phase record as the corresponding negative pair, on different labels. The ambiguity is a parallel-edge cycle. One of its two phase measurements can be refined by the missing sign to split the cycle. The [ledger](../artifacts/campaign57/horizons.json) scans radii 2 through 1260 for the difference between announced and hidden prices. These are worst-case statements for arbitrary centred fields. How strongly an actual arithmetic residual uses the new directions remains an empirical question.

In that scan 53 radii have a positive centre-1 loss and 14 have a strictly positive additional hidden-centre loss. The two sets happen to be disjoint in this range. The first loss of the first kind occurs at 180. The first of the second kind occurs at **225**, where $45,225$ at centre 1 have the same respective phases as $-150,0$ at centre 2. In fact for **every odd multiple of 225** take $r/5,r$ against $-2r/3,0$. The within-side residue conditions are equivalent to divisibility by 75 and 45, hence 225. No announced centre has a kernel on any odd radius. Indeed if $r,t$ are odd, $r-t$ and $r+t$ have different dyadic orders, one exactly one. For the partner to be integral its numerator must have higher order, giving an even partner. The endpoint $t=r$ also has an even partner. Thus the failure on this infinite family is caused entirely by hiding the chart. Retaining the centre bit makes all these examples identifiable from moments. Reversing the intervention, a nonzero phase ambiguity here is a target on which a known residue cut can be worth a full context bit.

## Twenty coordinates, integer recovery and orthogonal projection

In the [six-label model](lvii_pilot/gln/slopes.md#3-six-labels-give-a-five-vertex-graph) identify complementary triple pairs with edges of the complete graph on the five labels other than 1. Use opposite signs on complementary triples. The primitive space $K$ invisible to all pair marginals is precisely the kernel of unsigned vertex incidence in these ten coordinates. The twenty-coordinate inner product doubles the ten-coordinate one, leaving the projector unchanged. For edges $S$ compare merely reading the coordinates there with demanding the **orthogonal component** in $K_S=K\cap\mathbb Q^S$.

Write $C$ for a basis of the integral kernel and $D$ for one of the supported integral kernel, both in rows. In the exact elimination each has identity on its free columns, with every other entry integral. For an arbitrary integral input on the ten edges the least common multiplier of this component is the denominator of $(DD^\top)^{-1}$. On an integral primitive input it is the denominator of
\[
                         (DD^\top)^{-1}DC^\top .
\]
Indeed the projection then multiplies on the left by $D^\top$, which retains the solved coefficients at the free coordinates. For the unrestricted input the free unit vectors realize every right-hand side. By contrast every independent set of coordinate readings on $K$ extends to an integral basis of readings on $K$. A five-column minor of the unsigned incidence on five vertices is nonzero only for a connected odd unicycle. Leaf elimination gives absolute determinant two on every such minor, so the ratios between nonzero maximal minors on the kernel have magnitude one. This proves saturation for every projection to chosen coordinates, including dependent sets.

The [enumeration](fiftyseven/horizons_geometry.py) uses the 34 orbits of all 1,024 support sets under permutations of the five labels. The rows `mask,size,multiplicity,dimension,free,inner,witness` give both multipliers and, when available, a single input attaining the primitive multiplier together with its scaled projection. Each signed primitive vector extends to a physical **difference of two positive populations** by splitting its twenty entries into positive and negative parts and adding a common unit baseline. The pair marginals agree. This converts the denominator witnesses back to actual comparisons without assuming positivity of an orthogonal projector. The price concerns one specific metric operation, distinct from deciding the slope inequalities.


The nonzero supports give the following possibilities. Here the dimension refers to $K_S$. Each price pair is unrestricted first and primitive second.

| Dimension | Distinct price pairs |
|---:|---|
|1|$(4,4),(6,2)$|
|2|$(6,2),(15,5)$|
|3|$(12,4)$|
|4|$(9,3)$|
|5|$(6,1)$|

The joint primitive multiplier over all supports is **60**. In lexicographic edge order, masks 127 and 223 each select seven pairs with primitive intersection dimension two. Yet the primitive price rises from two to five. At 223 the input $(0,1,-1,0,-1,1,0,0,0,0)$ projects to $(2,2,-2,-2,-4,0,2,2,0,0)/5$. The signed lift of the input compares two strictly positive populations of total 24 each after the common unit baseline. This test makes the difference between selecting coefficients and demanding their metric component visible on a finite population. The actual Catalan menu imposes further restrictions. In this campaign [all three changes](campaign57_binthree.md) were ruled out at 132 and 429, the [1,430-dimensional receiver](campaign57_rebuilt.md) was reoptimized with one additional reading after a fixed exchange, and [changing the checkpoint](campaign57_basisstop.md) moved the worst obstruction. The [CM comparison](campaign57_jointlifts.md) prices a common lift under simultaneous leg demands. The projection calculation does not settle those unrestricted menu optima.

## Two deformed branches with both order and erasure hints

The [series and integer comparison](campaign56_twocharts.md) gives a genuine stream of independent correction digits. To make the timing explicit choose two independent marked inputs and retain the actual correction on each. Use $p=3$, $F(a)=a^{n-1}(a+\pi^{2r})$, in the low tie $(n,r,k,B,h)=(9,2,2,18,2)$ and high tie $(7,1,3,20,1)$. Write $a=\pi^k v$ with leading digit one. These choices test divisibility of $n$ and $n-1$ respectively. For horizon $M=B+h+1+m$ the discrepancy
\[
  \frac{F_{\mathbb Z_3}(3^k\chi(v))/3^B
        -\chi(F_{\mathbb F_3[[t]]}(t^k v)/t^B)}{3^{h+1}}\pmod {3^m}
\]
runs over all ternary words of length $m$, bijectively and prefix by prefix in the next $m$ input digits. Here $\chi$ uses the multiplicative integer representatives of the field digits. In both ties one normalized difference at input position $j$ has exact order $h+j$ and the other has larger order, by the linked calculation. Thus the difference of the discrepancies has exact order $j-1$. The [literal checks](fiftyseven/horizons_branch.py) use all 81 inputs per chart at horizons 25 and 26, with matching series and integer square roots and all earlier digits.

Here is a precise variant of the [charged rewrite problem](campaign56_rewrites.md). Alternately receive the two independent digit streams, one symbol per arrival. At **any** stop, after storage, disclose which branch has priority and request its correction so far. A reliable order bit in advance permits discarding the other arrivals. Thus $d$ independent ternary digits need storage, $d=2m$ without the bit and $d=m$ with it. An unknown priority at the stopping time requires simultaneous sufficiency for both replies. The location of the first priority may be chosen afresh at a stop. This model fixes the incoming order and prices a hint about the requested output order.

Install $d+1$ ternary slots, initially zero. Count every overwritten destination, including a new one. Use fixed schedules after public hints, with no free storage of source values. Every prefix must survive a lost **report** at an indicated slot. The erasure alone does not destroy memory. In the feedback variant a reliable bit before the first write identifies which of two disjoint groups contains this erased slot. The erased slot is held fixed across the possible stopping times. Let $g$ be the size of the disclosed group. Hints and the $d+1$ slots are accounted for separately from writes.

* With no feedback every changing digit needs two written destinations. Systematic storage and a running checksum attain $2d$.
* With one bit, split as evenly as possible. For $d\ge2$ the exact worst bill is
\[
                     d+\left\lceil\frac{d+1}4\right\rceil .
\]
For $d=1$ the bit identifies the failed slot and one write suffices.

For the lower bound suppose $g\ge2$. Every one of the $g$ slots must be written at least once. Otherwise losing another of them leaves at most $d-1$ varying symbols at the final stop. At an arrival with just one write its destination has to be outside the group, or the two possible arrivals could be indistinguishable then. Thus every arrival costs one or more, and an arrival with $v\ge2$ writes can account for at most $v\le2(v-1)$ writes in the group. The necessary excess over $d$ is at least $\lceil g/2\rceil$. One feedback class has size at least $\lceil(d+1)/2\rceil$.

The following construction uses the same slot bank and two update rules, activated by the bit. A group of size one simply uses the other slots. For $g=2h$ or $2h+1$ first put $h-1$ digits $A_i$ in reliable slots. Then enter $h$ digits $B_i$ in pairs of slots in the group. The two entries are $B_i$ and $B_i+A_i$ for $i<h$, with $B_h$ and $B_h+\sum A_i$ last. At intermediate stages the original $A_i$ are reliable. Once all pairs are in place, the single relation between the differences has every coefficient nonzero, so any one erasure permits complete recovery inside the group. At odd size store one more digit in the last slot and add it to the last paired checksum, maintaining the nonzero relation. Fill all reliable slots afresh with subsequent digits, overwriting the old $A_i$. There are enough reliable slots for the initial $h-1$ when the groups are balanced. This attains the lower bound in each class. The construction illustrates how overwriting an earlier reliable input can create a **real** saving.

At $m=4$, the four write prices with neither hint, just the order bit, just the erasure bit, or both, are 16, 8, 11, 6. The [archive](../artifacts/campaign57/horizons_branch.json) includes all chosen writes as linear forms on the physical correction digits and checks every prefix after each eligible loss. One menu of rules works with either branch requested. One may preinstall the larger bank and use a designated smaller active part with the order bit, assigning any erasure outside it to either feedback group. The optimality assertion for the smaller case uses **only** that active part. Granting access to all the surplus reliable slots can change a lower bound. If the feedback bit arrives only after all writes it cannot save any in this fixed schedule model. These digits come from an existing branch law, while the two-stream service and its permissions are explicit modelling choices. This leaves adaptive write addresses, physical destruction and the original five-slot slope menu separate.


## First returns with unrestricted repeats of individual readings

On the [six-step population](campaign57_sixturns.md) take separate purchased date histograms, even at the same setting. Each purchase is a new address. Require a closed physical route restoring the order and protection against $d-1$ arbitrarily located erased purchases. Keep the 120 assignments, or all orientations with the mark. The comparison separates two changes of permission that were combined in the earlier [joint-loss result](campaign57_jointloss.md).

| Lost dates | Separate, no repeats | Separate, repeats allowed | Joint, repeats allowed |
|---:|---:|---:|---:|
|0|9|9|6|
|1|12|12|10|
|2|18|15|14|

Add one for initial mark installation when orientation is required. Thus at two erasures three of the four saved units are attainable by mere replication. **At least one setting must still use a joint law, and one setting suffices.** The earlier 14-unit route repeats a joint law on dates 2, 4 and 5 three times at one setting, plus three separate date-4 readings one swap away, and comes home. The minimum amount of correlation at that price depends on the mark.

For all three new prices move with the six adjacent exchanges $1,2,1,2,1,2$ starting with the five slots numbered from zero. Lift each increase in inversion number positively and each decrease negatively to obtain the closed braid control of the earlier experiment. Buy these moving-slot prefix subsets at any visit, expressed as masks with low bit first.
\[
 \begin{array}{c|l}
 d&\text{purchases}\\\hline
 1&7,11,13\\
 2&3,7,5,11,9,13\\
 3&3,7,7,5,11,11,9,13,13
 \end{array}
\]
To certify optimality, keep the current permutation and the union of encountered prefix masks. Generate all walks of length at most eight that can return to the identity with the remaining moves, bounding by inversion distance. This gives 171 distinct closed menus. Intersect each of the 30 inclusion-minimal separation clauses of the real histogram tables with each menu. Five menus first feasible at length six and 42 at length eight have nonempty intersections throughout. Demand $d$ hits per clause, allowing repetitions. Choose a remaining clause, branch on every permitted hit, subtract its contribution to all clauses and memoize. This exhausts multisets because any optimum must use at least one such hit. At six moves the minimum numbers of readings are $3,6,9$, and they remain $3,6,9$ at eight. Longer closed walks take at least ten moves. The [binary distance bound](campaign57_jointloss.md#static-construction-and-lower-bound) requires at least $3,4,6$ dates respectively even before physical travel. This excludes every longer route from improving the displayed minima. The [replay](fiftyseven/horizons_geometry.py) checks actual histograms, and the tests independently check the opposite sign and the membership distances.

### The mark changes the required joint observations

Count one link for each additional date in the same recorded tuple. A joint record of $k$ dates therefore uses $k-1$ links. This count measures how many separate columns were put together. It does not impose a new charge on travel. At bill 14 before installation with two losses, **one link is sharp on the marked board, while two links are insufficient without the mark**.

At home buy dates 2 and 5 together. Along the six-move walk above buy two copies of each of the date-4 readings on subsets $7,13,11$. This spends eight dates and six moves. The [literal check](../test_composition57_horizons_joint.py) projects out all 28 pairs of purchased columns and checks all 240 marked hypotheses. The separate lower bound of 15 proves one link necessary. The penultimate date can therefore be worth buying even though its separate histogram never distinguishes assignments.

For the unmarked lower bound suppose at most two links suffice. For any assignment pair let $m$ count the differing individual date histograms, even if they are in joint records. At most $m+2$ erasures suffice to make the pair agree. Erase all differing columns, then leave at most one of the others in each joint record. Hence the multiset of columns must already hit all 30 separate clauses. It must also separate each pair of moving slots at least three times by the binary cut argument. The same 171 menus suffice. Fill spare budget with additional singleton readings even if the actual route returned to a menu more expensively. Enumerating all multiplicities summing to fourteen minus the least travel, constrained by these two requirements, leaves 773 multisets at six moves and eight at eight moves.

Give each such multiset every nesting of its columns into joint records, even ignoring whether they occur **together** on the chosen route. On an assignment pair a joined pair of dates can add one to the necessary erasures exactly if both marginal histograms agree but their joint histogram differs. For two such purchases both bonuses must cover every $m=1$ pair and their union must cover every $m=2$ pair. Enforce the column multiplicities even when the purchases overlap. For one triple to give two extra erasures, all its marginals must agree and all three projected joint pairs must differ. To give at least one, either a projected pair has a bonus, or all marginals agree and the triple differs. The [same test](../test_composition57_horizons_joint.py) constructs these equality relations on all 7,140 unordered assignment pairs from the actual winding records. No multiset survives either alternative. This bounds the least unmarked link count between three and six. It also shows why the successful pair of dates on the marked population cannot transfer unchanged.

**Change the loss clock.** For individual experiments, if each loss is announced immediately and future actions can depend on the losses, retry a failed purchase before moving. This costs $9+(d-1)$ in the worst case, before installing a mark. It is optimal for schedules branching only on erasure flags. Lose the first $d-1$ purchases. The remaining purchases still have to separate all assignments, and their movement including the initial wasted journey is a valid closed no-loss route. Retrying one column of a joint histogram in a separate experiment need not restore its tuple correlations. The argument does not assign that feedback price to joint observations.

The turn schedule distinguishes a billing issue from the [calendar controller](campaign57_twolaps.md), [cutoff and lost-flag tests](campaign57_missed.md), [two scalar losses](campaign57_twoholes.md) and [Niven deadline](campaign57_nivenwalk.md). In particular access to a late coincidence of two walks does not supply their past joint histogram. Conversely the [translated knot comparison](campaign57_nivenclock.md) can distinguish two traces from a paid position even when a complete primitive orbit misses the distinction. The transferable test is to specify which positions remain marked at the time of the decision.


## What crossed between the lines

1. **The union price can be exact even when the timing differs.** At the rank flag the 177 shared cases must be subtracted once. At the receipts, the seven competing legs make the price of an additional traversal depend on an already paid competitor. Returning that observation to purchases, the unit $X$ is precisely where a positive arbitrarily small toll gives growing memory. Restricting to one physical inventory kind removes the unit and restores stability. A common fixed mask law survives, while the ability to buy a question only after a pass has no direct analogue on a receipt already traversed.
2. **Marked boundaries change the kernel.** In the polygon experiment at price 14, all extra correlations can be concentrated at a single setting. After the setting is forgotten one pays at least 15 even with repeats. In the two-centre experiment one chart bit can be decisive at every odd multiple of 225. In reverse the polygon test suggests retaining a common physical cut rather than a separate basis in each chart. The label forest certifies this works on the spiral, a stronger statement than a dimension count on abstract angular slots. The [first directed interaction](campaign57_turngirth.md), [released exterior](campaign57_turnarchive.md) and [winding choices](campaign57_reflected.md) give different tests for prescribed populations or ordered signs.
3. **Choosing the measurement changes the arithmetic.** The coordinate lattice on the twenty triples is saturated on every coordinate projection. Orthogonal separation inside that same lattice has a universal multiplier 60. In the [common CM lift](campaign57_jointlifts.md) exchanging the assignment of two positive legs doubles $4M$ to $8M$, while the alternative third leg can preserve $4M$. On the measured octonion loops one axis bit can distinguish zero common moving rank from positive rank at identical spectra. The reverse prediction is to compute the intersection before choosing a sign, projection or lift. A ring action or a common diagram has extra relations beyond any of these scalar tests. For example the [delayed carry](campaign57_gainprojection.md) has to be tested on the [whole evaluation lattice](campaign57_gainbox.md), and searching other representatives cut the [order-21 price](campaign57_supply.md) to 665 on each side.
4. **Who knows the next loss matters.** The two active cells need 31 writes at the third request on one order. Two reservations can move the peak down to 29 only with a fourth date available. On a correction stream the same distinction between physical memory and a damaged report lets a reliable temporary symbol be overwritten at a saving. In reverse, treating failed saves as truly unavailable dates on the register tape changes the box endpoint, even at the penultimate turn. The two measured problems have different adversaries. A rotating profile of cost observations alone would conflate them.

The earlier in-campaign geometric results remain separate inputs. In particular keep the [projected addresses](campaign57_moreaddresses.md), [three phases](campaign57_thirdphase.md), [double powers](campaign57_windowbound.md), [spectral comparison](campaign57_tenth.md), [paid logs](campaign57_logturns.md), [order choice](campaign57_jointorders.md), [revision under drift](campaign57_driftrescue.md) and [finite four-menu test](campaign57_sevenbank.md). None is a claim that the angular kernel has predictive mass on observed arithmetic data. The [Niven programme](campaign57_niven.md) also distinguishes address, action, marked observation and physical motion. These comparisons do not yet identify a single underlying object on all six bridges.

## Campaign results

| ID | Actual outcome | Evidence |
|---|---|---|
| `operation-links` | For $N\ge6$ the mixed receipt machine requires $1106N+3055$ states for one purchase or $1134N+3018$ for all ties. Inventory adds 75. One kind restores stability, and diameter five permits both gains. | [Exact recurrence and stopping rule](campaign57_horizons.md#purchases-on-the-actual-receipt-graph) |
| `rigidity` | Against arbitrary retirement seed-first can guarantee only one active name. Middle-first guarantees two at issuance 30 and two swaps or issuance 33 and one swap. The latter uses just one added priority. | [Complete private profiles and every response](campaign57_horizons.md#adversarial-retirement) |
| `collatz-rival` | With the same one and three quotas at every depth the provisional gap is unbounded, still $q-1$ with two temporary blocks. Two actual cells need 31 writes after requests 1,3,2, against only 15 separate shortages. | [Permutation bound and visit duals](campaign57_horizons.md#quotas-eligibility-and-temporal-repair) |
| `metasearch` | A single joint flag reaches $10289/187489$. Repeated invertible labels give zero or seven extra products per omitted pair in a spectral family. Every lone two-edge path fails the prices at four and five. | [Actual matrices and common exterior](campaign57_horizons.md#repeated-full-labels-and-a-common-observation) |
| `primegame` | On the fresh windows one advance message for four possible horizons costs 87, 79 or five symbols with zero, one or two denials respectively. If the denial budget is also hidden, 92 suffice and are necessary. | [Disjointness certificates, dated prices and wire test](campaign57_horizons.md#primegame-advice-before-a-choice-of-horizon) |
| `hodge` | The twenty-coordinate primitive projections need joint multiplier 60 despite saturated coordinate readings. Equal-size seven-edge choices cost two or five. All three exchanges fail at 132 and 429. | [Projection prices](campaign57_horizons.md#twenty-coordinates-integer-recovery-and-orthogonal-projection) · [Physical exchanges](campaign57_binthree.md) · [CM](campaign57_jointlifts.md) |
| `singular-descent` | Two overlapping marks restore common motion with a sharp sign test at unchanged individual spectra. Four corrections per branch cost 16, 8, 11 or 6 writes under the four hint contracts. | [Measured intersection](campaign57_horizons.md#two-marked-loops-on-a-measured-octonion-module) · [Both deformations](campaign57_horizons.md#two-deformed-branches-with-both-order-and-erasure-hints) |
| `geometric-compression` | The missing centre adds exactly the mixed cycle rank in common physical readings. At every odd multiple of 225 both announced charts recover uniquely and the hidden one fails. | [Label forest and finite scan](campaign57_horizons.md#a-hidden-centre-on-the-very-same-labels) · [Angular pilot](lvii_pilot/gln/square.md) |
| `first-returns` | With two dates lost, separate closed routes cost 18 without repeats, 15 with them, or 11 with immediate retries. At joint price 14 one linked date pair suffices with the mark. Without it even two links fail. Prices precede installation. | [Sharp marked comparison](campaign57_horizons.md#the-mark-changes-the-required-joint-observations) · [Joint losses](campaign57_jointloss.md) · [Niven](campaign57_nivenwalk.md) |

## Next scoped questions

| Line | Next question | Control and return |
|---|---|---|
| operation-links | Which finite leg alphabets admit a uniformly bounded decision observer as tolls approach zero? Include quotas on purchases. | Predict from the exposed faces of the common gain vectors, then test on both mixed and series graphs with a physical reset. |
| rigidity | With three permitted withdrawals can two adversarial replacements both keep optimal activity? | Use a maximum-union transversal before every turn, and compare the price with the single extra priority 42 and with globally frozen letters. |
| collatz-rival | At unit early and triple final quota determine the largest gap as a function of depth, and the first depth where two temporary blocks beat one. | Return the 1,3,2 obstruction to all physical orders with a **shared** repair and reservation deadline and the free forward-looking assignment as control. |
| metasearch | Can any path survivor pay the exact pivot conditions, and can a joint flag plus a later individual flag raise the new threshold? | Start with the tight cross at $(4,1)$, preserve the common exterior on longer chains, and test the seven-product rule for selectors beyond diagonalizable rescalings. |
| primegame | If the extra arrival is seen only on reaching its date, what is the best early advice and the minimum paid wire installation? | Freeze the 96-date public clock and the parity non-improvement before a later tape, with prices at every earlier loss date. |
| hodge | Characterize denominator cancellation for eight-label primitive intersections. Continue unrestricted four-row and larger receiver redesigns and common CM lifts beyond the matching hypothesis. | Use the 127 and 223 contrast to choose support rather than rank, then demand positive populations, determinant and exact coefficient bounds on the same realization. |
| singular-descent | What is the joint heat law of the two loops? Price adaptive hint timing on the original slope menu and an actually destroyed slot. | Compare the six-write service with a shared fixed bank, include fresh branch horizons, and check full gain lattices and the 665-record defect under one more loss. |
| geometric-compression | On new spiral bands do the actual residuals use the additional hidden-centre directions? Can phase or winding replace a physical cut? | Freeze odd multiples of 225 versus neighbouring radii. Keep the paid revision, drift, translation, menu and finite power questions, including the all-length template and boundary-layer bounds. |
| first-returns | At price 14 without a mark, is the sharp number of links three, four, five or six? Can pairs alone suffice? | Test full and projected laws on the same routes. Carry first missing lifts to gluing at a branch and keep the Niven address versus action deadlines with damaged and complete clocks. |


## Replay

Run `python -B -m composition.campaign57 horizons` and `python -B -m composition.campaign57 horizons_branch`. The former needs the completed `sixturns` input. The [aggregate ledger](../artifacts/campaign57/horizons.json) and [branch ledger](../artifacts/campaign57/horizons_branch.json) keep the actual witnesses, prices and controls. The [main checks](../test_composition57_horizons.py) and [joint record checks](../test_composition57_horizons_joint.py) run with `python -B -m unittest test_composition57_horizons test_composition57_horizons_joint`. The machine-minimization and branch proofs are mathematical arguments. The programs supply finite checks on their hypotheses and special cases.

## Research omissions and constraints

### Policy restrictions

None of the nine experiments here required a policy-based omission. They concern the stated mathematical models.

### Interrupted investigations

An early advice exploration ran without the reduced duty cycle and was stopped when the host heated up. Two exploratory replays paused for extended thermal holds and were discontinued. The final replay uses one pinned CPU at ten percent duty and thermal pauses. An initial auxiliary profiling timer remained enabled at interpreter shutdown after the output file had been written. The output was checked against a clean replay with the timer disabled before shutdown. The archived results use matching files from separate runs. The advice trial covers every priority and parity date and the six elapsed counts at 16, 32, 33, 64, 96 and 128. The interrupted exploration does not establish optimality over arbitrary side information.

### Mathematical obstacles

* For `metasearch` the common-exterior filters still leave isolated arcs and cycles at four and five. A surviving price inequality is necessary only. Longer components, other exteriors and simultaneous product compatibility need further work. The rank-bit optimum allows a single joint query. The repeated-label formula concerns the displayed conjugated family.
* For `hodge` the twenty-coordinate projection imposes a particular metric. The physical receiver work has finite restrictions on entrants and deletions at high exchange counts. Global redesign, every four-change case, and common CM lifts outside the stated dimension hypothesis remain unsettled.
* For `rigidity` the proof takes exactly twelve names with two withdrawals left. Its private transversals need not control a third withdrawal. For `operation-links` the uniform formula uses the specified three licenses and toll path. For `collatz-rival` the family proves unbounded excess with fixed quotas and growing depth. It gives no matching upper bound over all tapes of a given depth.
* For `geometric-compression` the angular result prices arbitrary centred fields on known sides and radii, and cannot predict by itself the energy in actual residuals. The longer template, displacement and boundary questions in the earlier finite investigations remain open at unrestricted scale. For `first-returns` the marked one-link optimum leaves the unmarked price between three and six links. The movement result does not cover schedules adaptive to the histogram contents.

### Technical limitations

The replay uses the [earlier private profile census](campaign56_retained.md), [complete rank masses](campaign56_rankflag.md), actual release plan, and [six-turn separation clauses](campaign57_sixturns.md) as inputs. This panel did not repeat the original large enumerations used to justify those inputs. The primegame samples are disjoint stretches of a single run with a preinstalled catalogue. Transmitting an elapsed count has its own cost. The physical release test uses six named orders with both priorities and both sorting rules. It does not evaluate every processing order for the two active cells or optimize all future commitments. No additional issue of first-hit times is inferred beyond the measured deadlines.

### Scope deviations

The two deformations use a new service with an output priority and a bit identifying an erasure class. Its benefit depends on which report can fail, when the bit is supplied and the active slot count. The original LVI linear slope menu, adaptive erasure announcements and physically destroyed slots remain distinct. The measured loops use a common scalar direction for the guarded set and permit rotation of the fixed quaternion axes. This changes the attachment family while keeping each individual spectral law. The trit tariffs combine two separately certified services, so they give no common-memory optimum. The added physical-label forest, supported primitive projections and marked joint-loss comparison are extensions of the historical tests. Neither the finite loss calculations nor these additions replace the remaining questions under the [campaign plan](campaign57_plan.md).
