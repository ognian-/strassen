# Five missing dates can hide six positive paths to the same endpoint

[Question](fiftyseven/fivecuts.md) · [Four losses](campaign56_fourlost.md) · [Exact shift threshold](campaign57_offsetloss.md) · [Program](fiftyseven/fivecuts.py) · [Examples and finite bounds](../artifacts/campaign57/fivecuts.json)

The public weight is fixed. Keep the date of each surviving gap or displacement, and at least one survivor. Count distinct **nonconstant** gap profiles. Their run decomposition fixes the occupied set. The sharp maxima over lengths and weights are

| Five known erasures | Endpoint hidden | Common incoming endpoint |
|---|---:|---:|
| Gap | **8** | **6** |
| Displacement | **6** | **6** |

The earlier guess of five at the common endpoint fails. There is also exponential ambiguity on a sequence of larger loss budgets. The example uses independent placements of exceptional short gaps. They offer a way of asking ordered questions using surviving stem values.

## An exact bound with a fixed missing multiset

Call the five erased dates holes. Let a length $d>1$ occur at $k$ holes. For each of the five holes let $p_i$ denote its date in coordinates to be chosen. Consider the ordered list $i_0,\ldots,i_{4-k}$ of holes **not** carrying $d$. Start after a known non-$d$ if there is one. The total count of earlier $d$'s up to each such hole is divisible by $d$, since every completed run has length divisible by $d$. Thus
\[
                        v_{i_j}\equiv j\bmod d
\]
where $v_i$ is the date $p_i$ minus the number of earlier **known** non-$d$ dates. The origin and all five residues are common to every completion. Allowing all five rotations of the hole labels accounts for an unknown cut. If every survivor is $d$, use instead the condition that $v_{i_j}-j$ is constant modulo $d$ within each completion. This follows by comparing consecutive non-$d$ holes, leaving the cut between the last and first unchecked. In this case each other hidden multiplicity is divisible by its length.

For $k=1$ the simpler two-end rule suffices. Some observed run has length indivisible by $d$. Its missing element must attach to one of the two ends of this run, even if it joins two such runs. A movable symbol therefore occupies an end of one specified edge of the cycle of holes. Different flexible singleton symbols have different such edges.

Here is a short finite proof of the bound of six. In the patterns below $k\le3$ for repeated symbols. Use ranks on five holes, allowing the residues $v_i$ to vary arbitrarily as a **relaxation**. Every modulus $d>5$ can be replaced by 5 for this upper bound. In the anchored case, required ranks at any participating hole must already agree as integers because the ranks lie between 0 and 4. In the all-$d$ case draw the directed edges between successive non-$d$ holes in each retained linear list. Each edge imposes an increment of one. A simple cycle of the underlying graph, including a pair of opposed edges, has signed sum between $-5$ and 5. Consistency modulo $d>5$ forces zero, so integrating along paths even gives integer potentials. Reduction modulo five suffices.

* List the distinct permutations of each pattern on five positions. Assign moduli $1,2,3,4,5$ to the repeated symbols, allowing a repeated choice of 5 for distinct large lengths. For a singleton just distinguish length one from the two-end rule. At most one symbol has length one.
* For every repeated symbol other than one, try all $d^5$ residue arrays, keeping sets of compatible permutations. Try the anchored rule for all symbols and then one all-$d$ exception at a time where possible. If all observations are ones, the anchored tests suffice for every other symbol.
* Intersect these families across symbols. Discarding a subset of a retained set at any stage preserves the maximum. The [rank enumeration](fiftyseven/fivecuts.py) finds no set larger than six on $3+2,3+1+1,2+2+1,2+1+1+1$.

The patterns $5,4+1$ give at most five placements directly. With five singletons choose four of length greater than one. If all four are movable, their edges form a path on five vertices and the choice of unused vertex determines all four by working in from the leaves. With a fixed placement, remove its occupied vertex and use the same argument on the remaining edges. More explicitly, first propagate forced endpoints until all remaining movable edges have both ends free. If there are $j$ edges there are $j+1$ free vertices, so this forest is connected. This gives at most five.

## Mixing two multisets

For each symbol the missing count modulo its value is known from the visible dates. Remove those least nonnegative residues. The remaining whole blocks have fixed total length and fixed number, by the public sum $\sum_i 1/g_i$. Among partitions through five, only the following choices can differ. The strings here give the **hole symbols**, without prescribing their order.

| First | Second | Reason |
|---|---|---|
|14444|22333|two blocks of total length five|
|11333|12222|three blocks of total length five|
|$a$1333|$a$2222|one residual symbol $a>1$ and two blocks of total length four|

Each pair has different total contribution to $Q=\sum g_i$. At five losses, [the displacement shift theorem](campaign57_offsetloss.md) fixes $Q$ and all visible gaps. This already proves the displacement upper bound.

For the gap result, draw the five edges between successive holes. If one alternative omits $d$ altogether, its visible runs of $d$ are complete. In the other alternative a single hidden block of $d$ therefore requires consecutive holes with only $d$ between them. The same applies to the two consecutive pairs from four hidden 2's. A nonempty edge containing a different visible symbol blocks a join.

One endpoint observation used below is useful throughout. When all survivors are $d$, a date immediately after a non-$d$ run starts a run of $d$'s in blocks of $d$. At the calendar cut the distance back from date $n-1$ to the last occupied date is the number of immediately preceding $d$-dates, counting $n-1$ if applicable, reduced modulo $d$. If the complementary hidden symbols are all ones and occur at one hole or two consecutive holes, rotating that pattern through all five placements makes the count of terminal hidden $d$'s range from zero through the size of the $d$ block. For a cut in a visible edge one adds its fixed partial length. The other crossed visible edges have lengths divisible by $d$ in the cases using this rule, or there is just one nonempty edge as detailed below. Whenever all residues occur, the last occupied date takes both parities. The incoming numerator modulo three is $2^{t_{\rm last}}$, excluding a shared endpoint for all five.

**14444 versus 22333.** A visible non-4 forces the single 1 to an end of that blocking edge, so at most two first placements work. Five second placements cannot all work. Any nonempty edge would need to join both 2's and 3's in different placements. When all survivors are 4, the second alternative has at most two placements by splitting at one nonempty edge, in either order. Thus the sum is at most seven. To have seven, all five first placements must work, excluded at a common endpoint by the parity test.

**11333 versus 12222.** Each side has five cyclic possibilities. Each edge is used by exactly two placements on each side, for joining the three 3's or forming one of the two pairs of 2's. Any nonempty edge blocks at least one side there. The maximum sum is eight. A sum of at least seven needs all five of one side and at least two of the other. The full side requires all survivors to be its repeated symbol. The parity test reduces this side to at most four at a shared endpoint.

If the smaller side has three placements, there is only one nonempty edge, since distinct edges forbid distinct pairs of placements. The five holes are consecutive dates. When the smaller side has arc lengths $1,2,2$, its three choices shift the 1 across two successive 2's. Each exchange moves one occupied date by one. The two moved pairs are disjoint, so at least one does not cross the calendar cut. Its contribution changes the numerator at its rank by a unit times the corresponding power of three. All three cannot share an endpoint.

When the smaller side has arc lengths $1,1,3$, write $h_0,\ldots,h_4$ for the five consecutive holes. The three occupied pairs before the common $h_4$ are
\[
                   (h_0,h_1),\quad (h_0,h_3),\quad (h_2,h_3).
\]
Each comparison of neighbours moves one occupied date by two. With no wrap this costs one factor of three and can preserve the numerator only at the very first rank. The two changes cannot both be first. A cut at $h_1$ makes the second comparison disagree at the parity of the last occupied date, $h_0$ versus its predecessor. A cut at $h_2$ does so for the first, $h_1$ versus $h_0$. With a cut at $h_3$ the second comparison is unwrapped and already has $h_3$ before it. This exhausts the wraps. Thus the sum at one endpoint is at most six.

**The residual case.** If $a=2$, the second missing string is unique. In the first string the single 2 is fixed or sits at an end of one specified observed 2 arc. Start after that arc. At each interior placement of the 1 at most one end can receive the 2, by the earlier count of 3's modulo three. There are also two possible end placements of 1, so at most five first strings.

For $a\ge3$ the second alternative has a singleton $a$. If it is fixed across all completions where it occurs singly and $a>3$, the four-hole gap bound gives five. If $a=3$, the first side has at most five placements anyway. For $a>3$ a movable $a$ on the first side permits at most five choices by the preceding interior argument. A total of seven therefore needs the singleton in the second alternative at both ends of a specified arc. With either position the other four holes have to pair as 2's. Consequently the four intervening edges in linear order are empty or entirely 2. If $a>3$ the three hidden 3's on the first side now have to be consecutive in the remaining four positions, giving at most four first placements. If $a=3$, four hidden 3's and one 1 remain. With any observed non-3, their prefix residues allow at most two placements of the 1 in the absence of an internal 3 edge. Otherwise all visible 3's occupy the one external edge. Its length is two modulo three. At a cut in the four empty edges the distance since the exception varies through at least two parities as the exception moves. Indeed the five possible lengths of the terminal run are $0,1,\ldots,j$ and $j+1+q,\ldots,4+q$ with $q$ the length of the external edge. One of these two ranges has at least three consecutive terms. At a cut inside the external edge there are five consecutive possibilities up to a common shift. Thus the parity test again excludes five at one endpoint. All bounds follow.

## Attainment and a family growing exponentially in the loss budget

At length seven leave only dates 0 and 1, each with value 2. At weight four the five positions of a 1 among the 2's work, and so do the three positions of a run of three 3's among the other five dates with two 1's left. This realizes eight. For displacements without an endpoint the first six-way example is already at length six, leaving one 3 visible in the six cyclic orderings of blocks of lengths $1,2,3$ with that date in the long block.

For a common endpoint there is a general construction. Split $k\ge2$ holes into labelled groups of sizes $k_i$ with sum $k$, using at least one group of size two or more. Choose $d>1$ with
\[
                         d\equiv1\bmod 2\cdot3^{k-2}.
\]
Within group $i$ use $k_i$ arcs, one of length one and the others of length $d$, in any order. If the group starts at $u_i$, hide the $k_i$ dates $u_i+jd$ for $0\le j<k_i$. The next start is one beyond the last of these dates. Begin at zero and end at $n-1$. All surviving gaps are $d$, and all total squares agree.

Moving a 1 one step in its group changes just one occupied date by $d-1$. Its zero-based rank $t$ is at most $k-2$. Since $2^{2\cdot3^{k-2}}\equiv1\bmod3^{k-1}$ by successive cubing, the corresponding change in the incoming numerator is divisible by $3^k$. All choices therefore have a common endpoint residue. Taking a sufficiently large positive representative gives positive incoming paths on all choices by the inverse steps. Integrality at each step follows from the numerator congruence by peeling the latest occupied date first.

The ambiguity is at least $\prod_i k_i$, including $3^{k/3}$ when all groups have size three. This is a lower bound beyond five. Calendar length grows with the chosen separation $d$. For $k=5$ use sizes 3 and 2, $d=55$, $n=167$. Erase $0,55,110,111,166$. The six records in the [archive](../artifacts/campaign57/fivecuts.json) actually reach 242. The replay verifies every step from the displayed starts, including positivity. This attains both common-endpoint bounds.

## What to buy

In a group with the exceptional arc at zero-based index $j$, the surviving stem just before hole $u_i+hd$, $1\le h<k_i$, reads
\[
                    0\ (j<h),\qquad n-d+1\ (j=h),\qquad n\ (j>h).
\]
Indeed that date is occupied exactly for $j\ge h$ and the stem there is $n-g_t+g_{t+1}$. These are all the possible nonzero surviving stems. Thus the stem implements an ordered comparison with equality. Reinstating a missing gap or displacement instead tests just one candidate for equality.

On this family, restoring erased gap addresses takes exactly $\sum_i(k_i-1)$ questions in the worst case, even adaptively. A fixed list of surviving stem values takes $\sum_i\lfloor k_i/2\rfloor$. Each pivot can be distinguished and between consecutive pivots at most one untapped rank may remain. Taking odd pivots attains the bound. Adaptively the price becomes $\sum_i\lfloor\log_2 k_i\rfloor$. A depth-$r$ ordered search with equality has at most $2^{r+1}-1$ ranks, attained by median splits. The missing comparison at rank zero is unnecessary since the upper median can always be used. The lower bounds add because each query affects only one group. An adversary keeps the largest remaining ordered interval in that group. For the six paths, read stems 54 and 165 for a sharp price of two, versus three restored gap dates.
