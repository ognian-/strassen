# Campaign LII · What must a decision know?

[Report](campaign52.md) · [Interactions](campaign52_interactions.md) · [Replay](fiftytwo/protocol.md)

## A price test and its limits

Start with the exact feasible completions at each possible history. At a public information set $S$, the bill of a common decision is the minimum over decisions of the worst cost on $S$, with infeasible decisions assigned infinite cost. A question replaces that bill by its own cost plus the worst answer bill. For variable message lengths, put the answer cost **inside** this maximum. For an expected bill, weight by the number or probability of the histories that actually reach each child. When an installation is reused, take its union over children before pricing it. A common binary prefix code is another shared decision.

Consequently, a free question is useful only if it reduces the bill at a binding information set. A priced question must reduce the total including its own transcript. An upper bound on the value of inspection is the gap between a direct common decision and perfect disclosure. Equality of those bills can dispose of a whole family without learning a decision rule. A strict gap alone can mislead.

### The first paying perturbation

For [incidence](../artifacts/campaign52/learning.json), let $a_i,b_i$ be the two charges and $r$ the alternative. Write

$$
T=\min\{\max_i a_i+r,\max_i(a_i+b_i)\},\qquad
F=\max_i\{a_i+\min(b_i,r)\}.
$$

Then $F=T$ exactly when some **single** $i$ has both $a_i+r\ge T$ and $a_i+b_i\ge T$. This follows by distributing the inner minimum at each site. A clean transcript is always possible and cannot enable the reversal reserved for disagreement, so $F$ remains a lower bound. On the 640 old triples in both orientations, 1,096 of 1,280 meet this criterion.

Take the remaining 314 generator-nine triples after LI's first six. In the recorded orientation they all start at equality. Add $1,\ldots,6$ to one cell, keeping the other five fixed. These are held perturbations of known inputs. Price three adaptive equality queries with at most one lie, the first free and each further query at one. Permit reversal at rent three when all surviving cases have used their lie. The [recursion](fiftytwo/learning.py) carries the cell and its consumed-error flag, maximizes over feasible replies and minimizes over stopping and testing. Representatives also pass the older full policy enumeration.

| Increase | Strict gap on first side | Saves a unit or more | Strict gap on second side | Saves a unit or more |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 0 | 0 | 0 | 0 |
| 2 | 0 | 0 | 44 | 0 |
| 3 | 16 | 0 | 132 | 0 |
| 4 | 28 | 0 | 228 | 4 |
| 5 | 28 | 0 | 240 | 40 |
| 6 | 0 | 0 | 240 | 53 |

Each side of each row contains 942 cases. For example $a=(3,5,7)$, $b=(7,1,1)$, $r=3$ gives $(F,T)=(8,10)$ and a paid optimum of nine. Another instance with the same gap, $a=(1,2,3)$, $b=(5,1,1)$, $r=3$, gives $(4,6)$ and still costs six. The gap cannot price a noisy question by itself. A scaling control with $a=s(1,6)$, $b=s(8,1)$ and $r=3s$ gives bills 9, 15, 29 and 57 at $s=1,2,4,8$, against $9s$ direct. The reverse orientation starts at equality.

### When a deadline costs a bit

[Transport](../artifacts/campaign52/transport.json) uses the four physical matchings. After normalization $v\mapsto\min(v,v\mathbin{\mathrm{xor}}11)$ the retained target multiplicities must be bounded by the source counts. One omission gives 1, 1, 1, 0 choices. Two give 14, 14, 14, 1. Before the final matching is known one may promise position 2, then use a single bit to add 4 or 5. No pair works throughout. Disclosing the source first leaves this price unchanged. Disclosing the target first allows both commitments immediately. If both positions must be proposed, 27 of 105 tentative pairs work with at most one replacement and one bit. With three omissions $(2,4,5)$ is the unique common choice.

[Harmonics](../artifacts/campaign52/harmonics.json) restores **every** unused insertion pair and tests both colourings at price 14. The only two first-removal dates covering all twelve roots are 7 and 40. They split the roots six apiece. In either half the second removal must cover three disjoint pairs $\{33,41\},\{34,42\},\{36,44\}$. Thus three second choices, or two further fixed-width bits, are necessary and sufficient. The second choice need not specify an insertion. There are 105 insertion pairs which work across all twelve roots with suitable removals. The joint menu has six entries. The archived graph count measures distinct graphs priced by the colouring routine.

### Piecewise tariffs

In the [arm problem](../artifacts/campaign52/menus.json) let $p\ge0$ be the cost of installing arm 4, and $f\ge0$ the mismatch charge. Install each used arm once, charge one for using a delayed date, and maximize service over the announced possible waiters. With both arms and timing fixed before a nontrivial announcement is resolved, a delayed service cannot be fixed legally and three different arms are required. The price is $5+p+f$.

When the timing may adapt and exactly two waiters are possible, fixing the arms early costs nothing extra. Take the smaller entry on the applicable row.

| Demand and possible waiters | Without 4 | With 4 |
| --- | ---: | ---: |
| $(2,3,2)$ with $\{0,2\}$ | $6$ | $p+3+f$ |
| $(2,3,3)$ with $\{1,2\}$ | $6$ | $p+\min(3+2f,4+f)$ |
| Any other pair | $6+f$ | $p+\min(3+2f,5+f)$ |

With all three possible, early arms alone force $5+p+f$. If both choices can wait, the last row applies. The boundaries in $p$ are the differences of the two columns at $p=0$, clipped to nonnegative prices. [Enumeration](fiftytwo/menus.py) takes rational crossings of every affine service line before minimizing the worst charge. All values at endpoints follow by continuity.

For [Walsh](../artifacts/campaign52/walsh.json), normalize the Walsh fee to one and put the matrix fee at $r\ge0$. The pair $(1,2)$ is common to all 774,144 weighted cases through $r=1$, including equality. Above one, 165,888 cases lose this choice and no common pair remains. Adding $(0,2)$ covers the entire family. One bit is necessary and sufficient to attain the pointwise optimum there. The table computes the full arrangement of rational crossings, grouping identical physical price vectors.

For paths, a tariff bit confuses two actions with losses $(0,1)$ and $(1,0)$. A third action loses one in both states. At an ambiguous answer the minimax loss is $\min(c,1/2)$ for abstention price $c$. The lottery lower bound is the average of the two risks and equal mixing attains it. One flagged erasure can be repaired by two transmissions. An unknown single flip or erasure needs three. If exactly one flip is guaranteed, one transmission suffices by inversion but two can be ambiguous. These are losses before charging the number of transmissions.


## Encoding the decision

### Eleven slots

For [digits](../artifacts/campaign52/digits.json) the prior information is the received subsequence. There are 20 weight-three messages and 55 unordered deletion pairs for each. The sender of a query knows the receipt. Each answer is one bit. [Restricted-growth enumeration](fiftytwo/fibre.cpp) tries all 601,492 schedules of eleven coordinates up to permutation of the six coordinate names. Exactly 112 give every receipt at most two possible messages. Within each receipt the cost weight is its total number of realizations, including repeats.

For a fixed address code, use the shortest separating coordinate. This is equivalent to taking a global order of the coordinates with a deterministic tie break. Conversely for any such assignment, the optimal code is obtained by sorting the nonzero weights against the sorted leaf depths of a full binary tree. Every full tree shape is tried, so minimization in either order gives the joint optimum. A stop uses its own address. With a stop installed it is optimal to stop on singletons if its length is at most that of the cheapest query plus reply. If it costs more, removing it and always querying is at least as good. That option needs at least two different queries, so costs at least two bits per receipt.

The optimum schedule `01122303324` uses 708 stops of one bit, 104 queries to 0 and 288 to 5, each a two-bit address and a one-bit answer. One code is `0` for stop and `10`, `11` for the queries. The mean is $11+1884/1100$ including the eleven transmissions, below thirteen. The worst cost is fourteen. The schedule with most stops achieves 736, which illustrates why maximizing silence alone fails.

### When the same answer must serve two histories

The [reader experiment](../artifacts/campaign52/protocols.json) inherits four small masks 26, 27, 30 and 31 and the large versions obtained by appending hypothesis 5. Hypotheses are numbered from zero. The available queries are bits of masks 3, 12 and 21. A transcript can end with at most one flip or flagged invalid reply. At each site the original terminal test allows different decisions for the two disclosed histories, at limits 60 and 72. The stricter test requires the same decision, at 60 if a small history is possible and 72 otherwise.

With $n$ dates left, let $X$ be the clean hypotheses and $Y$ the hypotheses which have used their error. The number of remaining scripts is $(2n+1)|X|+|Y|$. After receiving the bit corresponding to mask $M$, replace them by $X\cap M$ and $(Y\cap M)\cup(X\setminus M)$. Invalid uses $M=\varnothing$. This partitions the scripts. A stopped leaf pays for the stop once per script, including faults scheduled later. For each static pair of prefix codes first compute minimum worst cost recursively. Then, with the root bound fixed, minimize total cost using the full remaining allowance at each child. Re-minimizing worst cost at each child could lose a better total. The [implementation](fiftytwo/protocols.py) replays every script.

For the original five dates the best two-address menu has worst cost 13 with no stop and 15 with a stop. For small mask 26 the total falls from 509 to 497. With all three addresses the worst remains 15 either way and the total falls from 594 to 526. The archive covers every installed menu, including those with worse prices.

**The common decision needs seven queries.** Hypothesis 5 returns three zeros. Hypotheses 1, 3 and 4 return the three distinct unit words. Pairing any one with 5 costs 72, too much for the common decision. A missing address therefore defeats any depth. On the all-zero transcript each address must be visited twice or a unit word can fake the transcript. With just six dates the very last address is being visited for the second time. Changing the last reply to one gives either a single mistake by the zero word or a single earlier mistake by that unit word. This excludes six. Ask every address twice and repeat the one with disagreeing binary replies. An erasure leaves another copy. This recovers the full word and all six words are distinct. At depth seven the optimized worst bill is 21 without a stop and 23 with one. For mask 26 the corresponding totals over the new fifteen scripts per hypothesis are 1,138 and 902.

### Closure rows under erasure

For the [2,092 signed boxes](../artifacts/campaign52/jones.json), group histories by their surviving column multiset. The fixed panel must hit each pair's mask of different rows. A single conditional read must instead lie in the **intersection** of these masks within a whole public group. To minimize the installed conditional menu, hit all those intersections. In both problems reduce to inclusion-minimal obligations, branch on every bit of an uncovered obligation and remove the obligations hit. The archive contains witnesses and the number of minimum panels.

| Erasures | Unequal pairs | Ambiguous groups | Fixed reads | Installed choices for one conditional read |
| ---: | ---: | ---: | ---: | ---: |
| 5 | 6,226 | 6,226 | 2, unique $(1,8)$ | 2 |
| 6 | 6,348 | 6,144 | 3, 143 optima | 4, 296 optima |

With six erasures, addresses 0, 1, 6, 100 suffice. First available choice uses them 9,288, 3,056, 18 and 4 times among ambiguous histories. Sending a raw address among 430 rows costs nine bits. Three fixed addresses cost 27 bits once. Installing the four conditional choices costs 36 bits once and two bits per selection if sender and reader share that menu. If both sides compute the same choice from public survivors, the selection message can be omitted. These are address costs alone. The values of the rows are separate.

### Common prefixes and shared relays

For [jets](../artifacts/campaign52/jets.json), substitute in each of two marked prefixes, charging a common substitution once while both marked inputs are in the same child. Padding is legal only on a pure leaf and costs real weighted depth. The recursion tries every splitting coordinate consistent with the residual prefixes and charges the total weight at the node. Enumeration of the prefix pairs gives the entire table by substitutions and padding. Sharing changes feasible prices but leaves all three efficient frontiers intact. Two unchanged controls cost 437 and 529. The incompatible third pair needs one substitution at depth cost 409, or two at 406. No padded solution improves these.

In [union geometry](../artifacts/campaign52/menus.json) two successive exchanges share one waiting ticket, unit relay channels and unit temporary positions. Among 868 adjacent tests a ban disconnects 76. The other 792 all admit two detours and also one wait with one detour. Extending the same reservation window gives a sharp capacity. With a ban other than 4 or 7, thirteen relay indices remain. Every square connects $b=16319$ to $b\mathbin{\mathrm{xor}}2^i$, $i=4$ or $7$. Using channel 4 requires endpoint flip 7 and conversely. Both use the intermediate vertex $b\mathbin{\mathrm{xor}}16\mathbin{\mathrm{xor}}128$. Thus at most twelve detours can coexist. Each of the 480 length-thirteen windows has twelve disjoint detours plus one wait. Fourteen are impossible. Restriction gives every shorter window.

For [target codes](../artifacts/campaign52/menus.json) first identify the two equal old addresses and keep the two resulting old colours distinct. On two old and three new vertices, every one of the nine remaining pairs is free, equal or unequal. Contract equality and keep the old edge. Incompatibility is exactly a loop. Among $3^9$ specifications the deletion-minimal failures number 3, 27 and 30 at sizes 2, 3 and 4. Minimal requirements for four colours number 3 at size five and 38 at six. At five, join two of the three new vertices to each other and to both old vertices. This completes a four-clique. Requiring five colours needs all nine inequalities.


## Frozen rules and changes of population

### Four sources, one boundary pattern

[RDIC](../artifacts/campaign52/rdic.json) keeps LI's first four priorities on each of 64 candidate recolourings. They are the sum and maximum of the overlap changes in the four channels, decreasing number of affected destinations, and patch size. LI's tie order chose candidate 23. On sources 7289 and 7480 test six downstream statistics, each with a single threshold in either direction. The first successful tie break prefers an **original** downstream bill of at least five at the affected destinations. It uses no recomputed outcome. Zero extra bits failed on both training sources.

Apply this fixed bit to sources 4387, 4243, 541, 634. In each, candidate 23 has downstream bill two and candidate 36 has five. The latter wins, reducing the four total bills from 35, 34, 35, 35 to 33, 32, 33, 33. This is one better than LI's rule on each, and optimal in the respective 64-entry menus. All four share the same decisive feature vectors. They test new source identities but provide only one pattern of evidence. Collecting all features from the snapshot cost 0.267–0.294 seconds per held case, followed by 12.35–12.61 seconds for cold verification of the chosen patch. Generating the exhaustive comparison set is additional research work. No end-to-end speedup follows.

### When there is no value in the next row

The [packing test](../artifacts/campaign52/learning.json) groups 456 held records into pools of size 2, 3, 5, 7 or 9. There is one common ordering for each size and tick price 2 through 5, restricted to available indices at the last short pool. The exact solver tries all permutations. It carries remaining budget between rows and bills the inherited setup and partial inspections. Each held row has length two. Reading the length therefore reveals nothing and still costs one bit per subsequent row. For **all twenty** settings the best fixed order attains the sum of the separately optimized pool costs. Even free knowledge of every row cannot improve it. Identity need not attain this bound. At size nine and price two, identity costs 1,222, reversal 1,218 and a fixed optimum 1,216. This is an existence calculation within a test family. There is no claim of predicting the winning permutation on another family.

For [angles](../artifacts/campaign52/learning.json) classify the sign of the weighted difference on the old overlap bins. Wrong signs cost two and abstention costs one or two. The extra sector records the population of $(p\mathbin{\mathrm{xor}}q)\cap t$. Over 27 training bins on the three old roots the largest reduction in optimal empirical risk per observation is $4/5$ for either abstention price. Buy only on strict improvement. At a frozen fee $2/5$, five purchases on 764 cases save two net units. On LI's fourth root the rule loses $19/5$ or $24/5$ on 157 cases. On the fresh fifth topology it buys nothing in 150 cases and ties the baseline. This transfer failure qualifies the gap test. A training average gives no worst-case guarantee on another root.

### Timing and identity

Under fixed label counts a single recurrence equality cannot change. The number of equal unordered pairs is $\sum_i\binom{n_i}{2}$. The [comparison test](../artifacts/campaign52/versions.json) therefore swaps two acquisitions of different labels, retaining the underlying per-label catalogue. For each label, optimize every admissible write sequence with the lifetime allowance of three or four. Since four live writes fit, a deletion cannot help. Enumerate the legal adjacent service dates with a split of three writes and at most one extra write at a different date. Each must precede reuse. Of twenty unequal swaps in each of the first three runs, fifteen alter at least one set of optimal dates. Swapping the first two positions makes dates 1 and 2 tie at 1,846,902 on the three-write run. In the fourth run ten of sixteen swaps alter the dates. Four pair equalities can change without destabilizing the first three runs.

[Continuation](../artifacts/campaign52/cohorts.json) keeps all 178 seen owners and the private-service and deadline constraints. In the two schedules owner 73 first arrives at date 12 or 71 with two companions. A within-date permutation putting 73 last works in exactly two ways in either schedule, with cost 95 and minimum adjacent-swap distance two. Replacing just one request by an unused identity gives a different answer. A necessary filter requires retaining all owners supplied solely by the removed request. Of 259,292 or 259,375 replacements, 6,585 or 6,587 pass the complete replay but only zero or thirty remove 73's private charge. In the second schedule replacing position 60 by request 24 suffices.

### Two phylogenetic tests

The [distance-three panel](../artifacts/campaign52/cohorts.json) excludes four nearest-neighbour interchanges that duplicate a tree. Add all other training edits, including the 49 original failures and every success. Refit on 2,789 training families using the candidate clades and triples generated there. The 26 selected probes pass every training family. The held unedited family already has minimum distance two. Of 930 held interchanges, seven fall to one, 921 give two and two give three. Of 22,220 retained leaf exchanges, seven give **zero** despite distinct input trees, 2,085 give one, 20,027 give two and 101 give at least three. Another 105 were excluded for duplicating or preserving a tree. A retained triple panel can fail on a new edit even if it repaired all known short pairs.

The [temporal replay](../artifacts/campaign52/founders.json) found a numbered A28 cohort, so the plan's wait for fresh data ended. The forty starts have distinct keys. Neither the seeds nor any later recorded keys overlap A27. The scoring modules match the three frozen XLVII source hashes. At rewards 6, 10, 12 use the second address and thresholds 11, 17, 96 respectively. The one-read rule pays one even on rejection. The second rule also pays for the other address on a pass. Regret compares with the positive part of each full-information net return.

| Reward | Buy on every start | Passes for both rules | One read net | Two-stage net | Regrets |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 6 | −240 | 2 | −43 | −45 | 43, 45 |
| 10 | 80 | 26 | 62 | 36 | 40, 66 |
| 12 | 240 | 40 | 200 | 160 | 40, 80 |

During the campaign a second complete cohort became available. Without changing any threshold, replay on forty A29 starts. Across A27, A28 and A29 all 360 recorded keys are distinct and the three seed sets are disjoint. The same three source modules retain the frozen hashes.

| A29 reward | Buy on every start | Passes for both rules | One read net | Two-stage net | Regrets |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 6 | −219 | 0 | −40 | −40 | 40, 40 |
| 10 | 101 | 32 | 73 | 41 | 40, 72 |
| 12 | 261 | 40 | 221 | 181 | 40, 80 |

The second read never changes a decision on either cohort. At reward six abstaining throughout wins. At ten and twelve buying on every start wins. Disjoint identifiers do not by themselves establish statistical independence.


## Tariff faces in the marked comparison

Use LI's finite and anonymous response models at order two. The three nonnegative charges are the paired question price and the row and column surcharges. Charge an additional $d$ on the first named row reply at two remaining invalids. Each value is a finite minimum or maximum of affine functions. The [exact linear-arithmetic computation](fiftytwo/chiral.py) asks whether one value exceeds a fresh threshold and the other does not. A maximum becomes a disjunction of strict tests and a minimum a conjunction. Only the finite price can be strictly larger on the nonnegative octant in these four tests.

The [certificate](../artifacts/campaign52/chiral.json) minimizes the largest of the three charges. No separating point exists at or below any indicated radius. The right-hand witnesses are entire segments $x=x_0+u v$ with $u>0$ throughout the intervals below. To verify a segment, at every min or max select the best intercept and then the best slope. Intersect the interval with the half-lines preserving each comparison. The first positive crossing bounds the validity of the resulting affine value.

| $d$ | Infimum | $x_0$ | $v$ | Valid for | Finite minus anonymous |
| ---: | ---: | --- | --- | --- | ---: |
| 1 | 16 | $(16,11,8)$ | $(1,1,-2)$ | $0<u<1/3$ | $2u$ |
| 4 | 16 | $(16,8,1)$ | $(1,1,3)$ | $0<u<1/3$ | $2u$ |
| 9 | $49/3$ | $(49/3,1,37/3)$ | $(1,0,1)$ | $0<u<1/6$ | $3u$ |
| 17 | $55/3$ | $(55/3,0,55/3)$ | $(1,0,1)$ | $0<u<1/6$ | $3u$ |

For the first three together the infimum is $50/3$. Take $(50/3,10,2)+u(1,-2,-1)$ for $0<u<1/9$. The differences are $1/3-3u,4/3+2u,3u$. These strict inequalities prove the upper directions arbitrarily near the infima. The lower directions are solver checks over the complete expressions.

Pointwise weak order survives any common composition by minima, maxima and identical added fees, by induction. Strictness may disappear if another branch wins. Equality at the unmarked value does not license charging an internal reply after forgetting its identity. At the four archived witnesses the zero-fee values coincide, and marking the first reply separates them. Moving the fee to the other reply changes the measured values. This concerns the finite decision model for marked exchanges. It supplies no general factorization or chiral-algebra identity.

## What the measured costs include

### Exchange and display

The [exchange replay](../artifacts/campaign52/exchange.json) permutes the prefix order with seeds 52 and 1052, interleaves caps and restores physical path indices. Each experiment has 28 cases. Both scans inspect the same nonbacktracking options, with their order alternated at every layer. The winning continuation must agree at every prefix. Aggregate physical paths and costs match the archived reference. The duplicate filter on the first 256 prefixes disables caching on all six shuffled series. A separately billed control forces construction.

For two observed layers let $a,b$ be the direct and cached times and $H$ the setup including the sample. With $n$ total layers forecast a gain if $a>b$ and $n>2H/(a-b)$. Bill setup, the whole chosen scan and just the two pilot layers of the other scan. This is a retrospective two-layer prediction using the realized horizon. The timings cover that inner comparison, excluding common path generation. Units below are aggregate seconds on the forced control.

| Seed | Cap in KiB | Hits | Direct | Cache with setup | Prediction with pilot |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 52 | 256 | 4,525,838 | 1.795 | 2.012 | 1.894 |
| 1052 | 256 | 4,462,688 | 2.557 | 2.923 | 2.670 |
| 52 | 1,024 | 30,224,256 | 4.069 | 4.798 | 4.530 |
| 1052 | 1,024 | 30,122,714 | 4.177 | 4.983 | 4.625 |
| 52 | 3,072 | 82,059,292 | 1.664 | 1.628 | 1.937 |
| 1052 | 3,072 | 82,059,292 | 1.485 | 1.494 | 1.759 |

In this run the large cap has identical hit counts with opposite timing signs. The [full repeated run](../artifacts/campaign52_repeat/exchange.json) preserves the physical paths, costs and hit counts. It changes the sign at the largest cap on seed 1052. The table gives repeated seconds with the same accounting.

| Seed | Cap in KiB | Direct | Cache with setup | Prediction with pilot |
| ---: | ---: | ---: | ---: | ---: |
| 52 | 256 | 3.642 | 4.160 | 3.814 |
| 1052 | 256 | 1.702 | 1.881 | 1.800 |
| 52 | 1,024 | 1.747 | 2.018 | 1.938 |
| 1052 | 1,024 | 1.822 | 2.119 | 2.019 |
| 52 | 3,072 | 2.124 | 2.088 | 2.478 |
| 1052 | 3,072 | 2.346 | 2.242 | 2.714 |

Thus forcing construction wins three of the four largest-cap comparisons across both runs. The sample disables all of them. The forecast including the pilot loses to direct on every series in both runs. Timing variation and concurrent workloads limit inference about other machines.

For [display](../artifacts/campaign52/display.json) reverse the two worker processes and freeze 288 calls per generator. Alternate implementation order within each process and include a serialization round trip. Charge 12.815 seconds for compilation independently to each series, plus its own load. Worker 1 first profits on call 138 and last loses on 137. Worker 0 first profits on 174 and last loses on 173. The terminal surpluses are 13.947 and 8.558 seconds. The horizon bounds the last observed loss only.

[A second build and replay](../artifacts/campaign52_repeat/display.json) charged 14.405 seconds for compilation. The corresponding first profitable calls were 111 and 171, with final observed losses on 110 and 170. Terminal surpluses were 18.484 and 10.976 seconds. Neither run reversed after the first profitable call within the fixed horizon.

### Physical widths and stored summaries

[Pascal](../artifacts/campaign52/slopes.json) encodes 363,353 integer pairs in units of at most 128. Each descriptor holds a four-byte payload offset, a four-byte escape count before the unit and a one-byte width. A reserved first coordinate flags an eight-byte pair, with the low bits of its global index in the second coordinate. Subtract the initial count modulo $2^w$ to recover its local index. This is unique since the block has at most 128 records and $w\ge8$. Choose the least total bytes per unit, preferring wider ties. All 25,605 descriptor bytes are billed even in fixed-width controls.

| Widths | Escapes | Total bytes | Simulated misses | Pack, decode, simulate in seconds, forward |
| --- | ---: | ---: | ---: | --- |
| 11 | 2,326 | 1,043,440 | 16,307 | 0.181, 0.586, 0.209 |
| 12 | 0 | 1,115,664 | 17,449 | 0.181, 0.569, 0.208 |
| 8 through 11 | 2,363 | 920,591 | 14,400 | 0.305, 0.572, 0.210 |
| 8 through 12 | 51 | 904,975 | 14,178 | 0.345, 0.568, 0.209 |

All pairs are decoded and checked in both orders. The 64-line, 64-byte fully associative recency simulation uses only actual active accesses and yields the same misses in reverse. Simulation time excludes forming the trace. Compact storage increases packing work.

[Steering](../artifacts/campaign52/steering.json) compares $k$ dirty leaves plus their distinct internal ancestors with a scan of all $n$ values. There are at least $k-1$ ancestors, and paths to the root also bound how many can be touched. A certified full scan allows skipping later dirty-set maintenance while staying in scan mode. If the next batch has at most $n/12$ writes, rebuild from scratch before reuse. This re-entry rule is a heuristic. Exact winners follow from the direct scan or rebuilt tournament, checked at all 17,424 dates for each schedule. At stride 43 bookkeeping drops from 701,064 visits in LI to 6,984 and 689,400 writes skip tracking. Alternating strides 43 and 1 in runs of twenty dates forces 432 rebuilds. The logs keep actual scans, refreshes and tracking work separate.

[Metasearch](../artifacts/campaign52/meta.json) fits on error sizes zero through two and holds out size three. Among 41,664 held appearances there are 668 distinct keys shared with training and 28,132 new keys. Training has 1,517 keys. A bounded frequent-items table decrements all tallies when a novel key finds it full. Reserve 36 bytes per potential dictionary entry and 41 per cached result. Every cap is too small to hold the full training dictionary. Score policies on a second pass of training and freeze the winner. At 4,096 bytes the chosen 28-entry table with a reserved subcache gives 2,962 hits against plain recency's 3,127. At 16,384 and 32,768 bytes the fit selects plain recency and achieves 5,902 and 6,247. Every answer is checked. These are payload budgets, excluding interpreter and allocator overhead.


### Exploration ceilings and lottery support

[Execution and lotteries](../artifacts/campaign52/policies.json) use separate price models. For execution each of two sequences contains 24 seeds. Use LI's rule on stride 11 and repeat at stride 17 from 52,000. There are four early exploration opportunities. The history rule stops further explorations after crossing the regret ceiling on any earlier seed. It cannot certify the first admission. A second rule asks a monitor whether the proposed action fits the current ceiling, paying one unit per request even on a refusal. Include the switch and exploration fees in that test. Both audits use the full score vectors to compute regret. The monitor has privileged data, whose production cost is outside this information-price comparison.

| Switch fee | Admission ceiling | Explorations admitted | Net saving over fixed 15 at stride 11 | At stride 17 |
| ---: | ---: | ---: | ---: | ---: |
| 1 | Unchecked | 4 | 20 | 118 |
| 1 | 2 | 0 | −4 | −4 |
| 1 | 3 | 2 | 20 | 118 |
| 1 | 4 | 4 | 16 | 114 |
| 2 | Unchecked | 4 | 16 | 114 |
| 2 | 3 | 0 | −4 | −4 |
| 2 | 4 | 2 | 18 | 116 |
| 2 | 8 | 4 | 12 | 110 |

The priced permit enforces the ceiling **on exploratory admissions**. Other dates can have regret up to 128. Even the tighter settings can save more than unchecked exploration, since refusing an early experiment can improve the subsequent path. The historical rule at ceiling three and switch fee one admits two and loses four units on both strides.

For the lottery, train on 24 windows of 512 rotations and hold out the other 16, splitting before start 4,336. The fifteen fixed orders are common to both populations. Normalize the loss against the best and worst scores within each rotation, using denominator one on ties. Take averages on consecutive groups of sixteen, then minimize the maximum group loss over training, trying every support of size at most three. The linear programs give the following floating-point prices.

| Support | Chosen indices | Training maximum | Held group maximum | Held individual maximum |
| ---: | --- | ---: | ---: | ---: |
| 1 | 0 | 1 | 1 | 1 |
| 2 | 2, 9 | 0.86168 | 0.95906 | 1 |
| 3 | 6, 11, 13 | 0.74215 | 0.86595 | 1 |

Every fixed order reaches one even after grouping on the held data. A fair coin on the learned pair gives 0.95774 there and needs one random bit per selection. The grouped criterion matters. Strict improvement over one on every individual rotation requires a support escaping every set of simultaneous worst choices. A tie across all choices has zero loss and imposes no condition. The area scores are integers at most $512\cdot 200000000$ and a positive residual gap is much larger than floating-point resolution at one. Exact enumeration finds 63 minimal triples on training. The frozen lexicographically first triple $(0,5,12)$ reaches 0.94411 in training but one on held data. The held and pooled populations each need four, with the same 26 possible minimum supports. Those are retrospective diagnostics.
