# Can a controller pay all deadlines with one stream?

[Physical graph](campaign59_passage.md) · [Prospective question](fiftynine/prices.md#beyond-the-first-five-swaps) · [Binary counts](fiftynine/reserve.py) · [Route roles](fiftynine/wildcards.py) · [Orientation](fiftynine/interleaving.py) · [Checks](../test_composition59_passage.py)

**An alphabet price and a bit deadline give different answers even when one controller minimizes every alphabet.** On the two signed stock observations of 539, paying the terminal minimum forces the entire binary word to arrive by the first nonconstant action. One additional bit, paid **once for all boards**, pushes most of the word past that action. Paying the best binary benchmark at every intermediate date with a common additive allowance leads instead to exactly two or three extra bits for all sufficiently large batches. The mechanism also supplies an exact finite rounding theorem on Boolean cubes.

## Contract and results

Use the [optimal recovery schedules](../artifacts/campaign59/passage.json) with one forbidden intermediate address per board, or none. Promise feasible losses. Fix the two reading windows $(3,3)$ or $(3,4)$. On a batch of $n$ boards the sender sees all damages and sends one binary stream. There is a public fixed budget at each date. The receiver uses its prefix to execute that many swaps on every board, keeping termination as a separate outcome. No communication by silence, variable timing or access to the actual lost address. Compare exact optimal recovery on **each** board. Other constraints on a shared machine could change the prices.

| Windows | One-board minimum final routes $k$ | Swaps at which the number of histories first reaches $2,3,\ldots,k$ |
|---|---:|---|
| 3, 3 | 4 | 5, 6, 13 |
| 3, 4 | 8 | 4, 5, 6, 10, 11, 13, 18 |

Both have exact $m^n$ history minima at these dates by products of actual menus and incompatible sets. Write $b_m$ for cumulative bits through the date with $m$ histories. We permit bits to arrive immediately before their use. We ask for the smallest integer $c$ such that all dates can use
\[
                        b_m=\lceil n\log_2 m\rceil+c.
\]
At moves preceding the first branch set the bill to zero. A controller can ignore unnecessary bits.

| Case | Exact finite results |
|---|---|
| $k=4$ | $c=2$ at 29, 34, 37, 39, 41, 42, and every $n\ge44$. At every other positive $n$, $c=1$. |
| $k=8$ | $c=1$ at 1, 2 and 4. It is three at 34, 37, 39, 41–44, 46, 47, 49, 51, 52 and every $n\ge54$. At 40 and 48 it is **two or three**. At the other positive sizes it is two. |

For the first line we obtain an exact rule for **arbitrary** nondecreasing bit budgets. The second line combines three independent lower tests and several feasible physical menus. The detailed tables are [initial bounds](../artifacts/campaign59/reserve.json), [forced moves and finite capacity counts](../artifacts/campaign59/wildcards.json) and [closing 21 of the 23 residual cases](../artifacts/campaign59/interleaving.json). No inference from smoothness in $n$ is made. For example $k=8$ goes from two spare bits to one and back over sizes 3, 4, 5.

## 1. A rare compulsory movement

At the first branching swap, one damage forces a reading disjoint from all other members of the terminal incompatible family. With $k=4$ this is `ADaCBbcd`. With $k=8$ it is `AaDCBbcd`. At every later costly date there is an $m$-element incompatible family in which exactly this member uses the distinguished class of first prefixes. The panel checks **every optimal path** for those demands. A choice of convenient representatives alone would not give a lower bound. On the upper side there is an actual menu tree with exactly one route on the exceptional side.

First impose only the first branching deadline and the final total, allowing the rest just after the first branch. If $b$ bits are due early and $B$ overall, the exact condition is
\[
       \sum_{i=0}^n\binom ni
       \left\lceil\frac{(k-1)^i}{2^{B-b}}\right\rceil\le 2^b .
\]
Each pattern with $i$ ordinary positions has $(k-1)^i$ pairwise incompatible final demands. Different patterns cannot share early words. Conversely pack the leaves of the actual product menu in blocks of capacity $2^{B-b}$ within each pattern. A controller can use a fixed tie rule for cases served by multiple leaves.

* With $B=n\log_2 k$ the entire capacity is needed. The all-exceptional pattern has just one leaf, so any positive tail wastes capacity. Thus $b=B$.
* With $B=n\log_2 k+1$, $b=n+1$ suffices by bounding the extra rounding by $2^n$. For $n\ge2$ it is necessary. A budget of $n$ forces just one prefix per pattern and $(k-1)^n>2(k/2)^n$. At $n=1$, one early bit works.

With a balanced $k/2,k/2$ first split under the same disjoint-demand promises, $b=n$ suffices at the terminal minimum. Arity and time of branch alone miss the effect.

## 2. Why several dates can add

Treat each binary prefix of length $b$ as a cylinder of fair-bit mass $2^{-b}$. At a single date, distinct incompatible cases require disjoint cylinders. Across dates, for a given pattern of rare and ordinary actions the same mass can be reused. Different patterns always occupy disjoint mass. Consequently
\[
       \sum_{i=0}^n\binom ni
          \max_{2\le m\le k}(m-1)^i 2^{-b_m}\le1.                     \tag{1}
\]
The term under the maximum before discounting for rounding is the probability of one pattern from a Bernoulli experiment of ordinary probability $(m-1)/m$. These parameters are distinct. Disjoint small neighborhoods of their means retain probability tending to one for their respective laws. Thus the left side differs from $\sum_m m^n2^{-b_m}$ by $o(1)$ when the latter is bounded. The full cumulative price comes from histories typical of different dates, despite the identical address mechanism.

There is a matching useful sufficient bound. For the actual nested product menu put one required binary slot at each leaf. At a parent with children needing $l_1,\ldots,l_j$ slots put
\[
             \left\lceil\frac{l_1+\cdots+l_j}{2^{b_{m+1}-b_m}}\right\rceil
\]
slots. Child slots can be assigned arbitrarily to these extensions. At each level the additional normalized capacity from rounding is at most $m^n2^{-b_m}$. Hence $\sum_m m^n2^{-b_m}\le1$ suffices, giving $c\le\lceil\log_2(k-1)\rceil$.

For a **uniform finite lower bound**, write $\lambda_m=1$ at powers of two and $1/2$ elsewhere. Replace $2^{-b_m}$ in (1) by $2^{-c}\lambda_m/m^n$. The undiscounted sum of maxima is nondecreasing in $n$. An observer of one extra sample can always ignore it, or use the elementary inequality that a sum of maxima dominates a maximum of sums. Exact integer evaluation first exceeds two at 50 boards for $k=4$, and four at 435 for $k=8$. We improve the second threshold below. The asymptotic argument is independent of these finite computations.

## 3. An exact rounding lemma for flexible actions

A word of length $i$ on $0,1,*$ is a face of the binary cube. It can be assigned to any compatible vertex. At each vertex install any number of slots, each with integer capacity $C\ge1$. Every word must be assigned, without exhausting any slot beyond its capacity. Then the exact minimum total is
\[
                     M_i(C)=\max\{2^i,\lceil3^i/C\rceil\}.
\]
**Any balanced distribution** of that number of slots among the vertices works. The $2^i$ point faces and the total count give both lower bounds.

To prove sufficiency first bound the number of faces wholly inside a subset $A$ of density $x$. As a proportion of all $3^i$ faces it is at most
\[
                         h(x)=\frac{x}{2-x}.
\]
Split the cube into two halves with densities $a\ge b$. A crossing face uses the intersection of the halves after identifying their coordinates. Induction therefore gives the fraction at most $(h(a)+2h(b))/3$. At fixed $a+b$ this convex expression is maximal at an endpoint, so it remains to consider $a=b$, $b=0$, or $a=1$. In each case it is at most $h((a+b)/2)$. In the last two cases clearing positive denominators reduces the inequalities to $a(1-a)\ge0$ and $b(1-b)\ge0$ up to positive constants. Dimension zero starts the induction.

Let $N=2^i$, $r=M_i(C)/N$, $L=\lfloor r\rfloor\ge1$. A balanced allocation gives $A$ at least $N\max(Lx,r-(L+1)(1-x))$ slots. After division by $Nr$ this is at least $Lx/(L+1-x)$, by intersecting the two bounds as functions of $r$. This quantity dominates $h(x)$. Thus capacity in every $A$ covers all demands confined to $A$. Applying Hall's theorem with integer unit copies of slots proves the claim. The proof uses the whole compatibility family. Merely having enough destinations and enough total capacity does not imply the theorem for a general receiver.

## 4. Return to the four physical routes

Filter the [archived cases](../artifacts/campaign59/passage.json) to those with a feasible optimum. Index from zero, with the clean case first. Cases outside the sixteen relevant addresses use the clean solutions. The [four-route certificate](../artifacts/campaign59/wildcards.json) groups them as follows.

| Role | Case indices | Behavior |
|---|---|---|
| 0 | 6, 8, 10 | First ordinary continuation |
| 1 | 0, 1, 3, 9 | Second ordinary continuation |
| 2 | 4, 7 | Either ordinary continuation through swap twelve |
| 3 | 2, 5 | Exceptional route from swap five |

The actual paths agree through swap four. The ordinary ones agree through five. There are two implementations of role 2, sharing the appropriate ordinary prefix through twelve. For the converse use the demands 6, 1, 4 and 2. At five the last is separated. At six roles 0 and 1 are separated. At thirteen all four are separated. Thus within a fixed first pattern, with $i$ ordinary positions, the exact number of swap-six slots is $M_i(2^{b_4-b_3})$, using the subscript $m$ for the number of affordable histories. Roles 0 and 1 supply the forced bits, role 2 the free face, and role 3 stays fixed. The receiver can use one of the compatible implementations once its assigned bit is revealed. All demands of one role are served by the same continuation for that bit.

The full feasibility test is
\[
   \sum_{i=0}^n\binom ni
     \left\lceil\frac{M_i(2^{b_4-b_3})}{2^{b_3-b_2}}\right\rceil
      \le 2^{b_2}.                                                     \tag{2}
\]
Every ceiling is necessary by disjoint demands, and the slot assignments give the reverse construction. Evaluating through 50, then using (1), proves the first result row. At 13 boards the repeated fixed tree would already consume two spare bits. It loses one by preventing the same damage from making different legal choices on different boards.

## 5. Eight physical routes and a stronger lower bound

Now $(3,4)$ restores all 102 outages. The generic controller admits eight roles. Use the same convention for the indexed cases. Spaces in a string of roles separate different groups.

| Role | Case indices | Lower-bound representative |
|---|---|---:|
| 0 | 3 | 3 |
| 1 | 15, 16 | 15 |
| 2 | 8, 10, 14 | 8 |
| 3 | 0, 1, 4, 12 | 1 |
| 4 | 6 | 6 |
| 5 | 5, 9 | 5 |
| 6 | 11, 13 | 13 |
| 7 | 2, 7 | 2 |

On the representatives the following distinctions are compulsory. At four isolate 0. At five separate $G=12345$ from $F=67$. At six distinguish 2 and 3. At ten also separate 6 and 7. At eleven separate 1 from 2345. At thirteen distinguish 2, 3 and 45, then at eighteen distinguish 4 and 5. The proof checks disjointness of **all** the appropriate sets of physical continuations through the specified moves. Sharing other earlier readings remains permissible.

Put $D_j=2^{b_{j+1}-b_j}$. First fix the $i$ positions other than role 0, and inside them the $g$ positions in $G$, leaving $f=i-g$ in $F$. Symbols in subscripts on $b,D$ always refer to alphabet sizes. The latest requirements give the following consecutive lower bounds on binary slots.

1. After 1 has been separated from 2345, let $u$ count the positions still in 2345. At alphabet size six the necessary slots are at least
\[
 R_u=\max\left(2^u,\left\lceil
     \frac{\sum_{v=0}^u\binom uv2^{u-v}\lceil 2^v/D_7\rceil}{D_6}
                           \right\rceil\right).
\]
Here $v$ counts positions in 45. Its locations are known by alphabet size seven. On the other positions, 2 and 3 are distinct. The independent $2^u$ bound takes only these two roles.
2. With the $F$ values fixed, at alphabet size five require $P_g=\max(2^g,\lceil\sum_u\binom gu R_u/D_5\rceil)$. The different locations of 1 are disjoint at size six. At size four require $T_{g,f}=\max(2^g,\lceil 2^fP_g/D_4\rceil)$.
3. At size three the count for the fixed positions is at least $\lceil T_{g,f}/D_3\rceil$. Sum these with weights $\binom ig$, divide by $D_2$ and round up for each $i$. Finally sum over $i$ with weights $\binom ni$. The result may not exceed $2^{b_2}$.

### Finite cutoffs without extrapolation

Dropping integer roundings in these recursions is equivalent to taking measures of disjoint sets of binary words. The resulting discounted lower bound has a simple probabilistic description. For each stage $m$ use the uniform product law on one of the nested sets of roles
\[
 \{0,2\},\quad +6,\quad +3,\quad +7,\quad +1,\quad +4,\quad +5.
\]
At four swaps the pattern of 0 is observable. At five, the pattern of $F$ within its complement is observable. At eleven the locations of 1 among $G$ are observable. At thirteen the locations of 45 among the remainder are observable. Any rule that stops at one of the seven stages on these observations alone gives the lower bound
\[
                    \sum_{m=2}^8\lambda_m
                     \Pr_m(\text{rule stops at }m)\ \le\ 2^c.           \tag{3}
\]
Indeed, at the selected date the $m^n$ role words in the corresponding experiment are pairwise distinguished. A word selected at another date can share no binary cylinder with that selection, since the decision to stop uses only the distinctions already forced on the entire representative population. Each selected word uses at least $\lambda_m m^{-n}2^{-c}$ mass. This argument uses a common decision rule across laws.

Optimize the left side by backward maxima. It is nondecreasing with $n$, because one may use the rule ignoring the last coordinate. Using only the first two patterns, the first crossing of four is at 121 boards. Using all four patterns, it is at **85**. The [integer counts](../artifacts/campaign59/wildcards.json) compare just below and at the cutoffs with common denominator $2\cdot840^n$. Thus the remaining exact finite checks need cover only $1$ to $84$.

### A second reading of the same role

A stronger finite lower bound comes from substituting 14 and 12 for representatives 8 and 1 while studying the deadline at ten. The first representatives are still needed in the direct bound at six. At ten, representatives 12 and 14 cannot share a prefix. A prefix accommodating 15 cannot accommodate 12. Assign it type $X$ if it cannot serve 12 and $Y$ otherwise. Consequently 14 and 15 both force $X$.

For a fixed $F$ word and a specific $X,Y$ assignment with $j$ positions in $X$, put only 14 or 15 on those positions and 12 elsewhere. The $2^j$ subsets of positions using 15 must be separated by eleven. Thus at ten each such assignment needs $a_j=\lceil 2^j/D_5\rceil$ slots. Some of these slots have unused capacity at eleven.

With a prescribed subset of $s$ positions using 15, the previous lower test still requires $R_{g-s}$ at eleven. The base demands for that subset already forced $2^{g-s}$. Any additional slots can go only to assignments with $j\ge s$. Therefore for each $t$ the excess above the base in the region $j\ge t$ is at least
\[
   \left[
   \sum_{s=t}^g\binom gs(R_{g-s}-2^{g-s})
       -\sum_{j=t}^g\binom gj(D_5a_j-2^j)
   \right]_+ .
\]
Use the maximum over $t$, divide by $D_5$, round up and add $\sum_j\binom gj a_j$. This replaces $P_g$ in the earlier bound. The [certificate](../artifacts/campaign59/interleaving.json) checks the required disjointness on these different physical addresses. It settles eleven more sizes. This transfer needs both alias choices. Using 14 and 12 already at swap six would assert a separation that fails there.

## 6. Constructing the upper schedules

### Frozen implementation

The actual nested menu after the first two decisions splits $G$ into $12$ and $345$ at six, distinguishes 6 and 7 at ten, separates 1 from 2 at eleven, 3 from 45 at thirteen and finally 4 from 5. The slot recursion of §2 on this product gives the first upper bound. Collapse equal multiplicities of instantaneous roles. For example, on $z$ positions still labelled 345 at eleven, the number of slots from the last two branchings is $\lceil\sum_{v=0}^z\binom zv\lceil2^v/D_7\rceil/D_6\rceil$. The simpler full multiplicity recursion is a [control through seven boards](../artifacts/campaign59/reserve.json).

At $n=4$ the frozen choice would need 37 first slots against the available 32 at $c=1$. The physical schedules permit 4 and 5 to accompany either side of the earlier split. The small [assignment table](fiftynine/wildcards.py) was found by integer constraints. For each word with 4 or 5, temporarily replace 5 by 4 and read the original 4 versus 5 pattern as a binary index into the entry. That digit specifies a binary word assigning each position to the two prefixes. The checker verifies each fixed letter and counts all 25 or 125 completions in the respective blocks of two or three $G$ positions. At eleven the count for each prefix is a sum over subsets indicating 1, with two final slots per word. Here $D_7=1$. The resulting first budgets for $i=0,\ldots,4$ are $1,1,1,2,13$. Their binomial sum is 32. The use of other boards to decide an individual 4 or 5 is essential to this construction.

### Simultaneous placement of flexible positions

For general sizes orient the two $G$ branches as $X,Y$. For now use one orientation throughout. Role 1 has to follow $X$. The representatives of roles 2 and 3 go to $X$ and $Y$. Roles 4 and 5 are flexible until thirteen. At eleven after the $s$ positions occupied by role 1 are given, put $u=g-s$. Each face of the remaining binary cube with $v$ free positions requires $q_v=\lceil2^v/D_7\rceil$ slots at thirteen. These are allowed to go to any compatible vertex. At each vertex with $l$ fixed or chosen $X$ letters allocate $m_l$ slots at eleven, giving $D_6m_l$ destinations at thirteen.

A sufficient and necessary test for these symmetric allocations is the following inequality for all intervals $[a,b]\subseteq[0,u]$.
\[
 \sum_{l=a}^b \binom ul m_l D_6
 \ \ge\
 \sum_{\substack{h\ge a\\h+v\le b}}
                  \binom uh\binom{u-h}v q_v .
\]
The right counts demands with $h$ forced $X$ letters whose possible weights lie inside the interval. Any union of weight sets splits into intervals and a demand window is connected. Hence the inequalities give a matching at the level of weights. Average each assignment over coordinate permutations to lift it to a fractional matching on individual partial words and compatible vertices. Transitivity holds on faces of each type, and on vertices of a fixed weight. Integral capacities and bipartite matching yield an actual integral assignment. The proof is constructive by matching, although the full product tables can be large.

Start with one slot per vertex. Process left endpoints downward. Increase an allowed entry whenever an interval lacks capacity. Previously met inequalities remain true. In one variant fill available slots at the next earlier date before buying new ones. The archive checks all interval inequalities after assignment. At ten the number of slots needed for a specific binary word with $j$ letters $X$ is
\[
           C_j=\left\lceil
             \frac{\sum_{s=0}^j\binom js\,m^{(g-s)}_{j-s}}{D_5}
                  \right\rceil .
\]
The superscript refers to the dimension just used. The capacities are symmetric separately for this $g$ and each $s$.

### Returning the information to the physical ordering

The previous placement still risks stranding capacity one level earlier. A late choice can **reverse** the two branches. The [joint paths](../artifacts/campaign59/interleaving.json) certify both readings on a common prefix through swap nine. In the second reading, the cases numbered 1 and 4 join 14, while 8 and 10 join 12. Case 0 can follow either complete clean choice. The early branches exchanging roles are precisely those distinguished before swap ten. The later readings give independent access to 12 versus 14. The controller implements this exchange without knowing the late orientation before swap ten.

Let $T$ be an arbitrary function from the $2^f$ values on $F$ to subsets of the $g$ positions. For a fixed early orientation word $a$ the needed number of slots at six is at most
\[
           \left\lceil\frac{\sum_{w\in\{0,1\}^f}
                        C_{\lvert a\ \mathrm{xor}\ T(w)\rvert}}{D_4}
                          \right\rceil .
\]
Use the corresponding physical choice on each coordinate once $w$ arrives. The sender knows all the eventual readings and assigns prefixes accordingly. The receiver only executes their shared beginnings. Sum over $a$, then apply the earlier ceilings at five and four.

The implementation compares no reversal, reversing all positions on one of the later bits, independently reversing the first $z\le\min(f,g)$ positions, and reversing groups of almost equal size, one per later bit. For a group of length $l$ with $j$ early ones the polynomial $x^j+x^{l-j}$ records both outcomes. Multiply these factors and count their multiplicities. Only actual assignments give upper bounds. An average used to decide whether to test an extra assignment is never accepted as a schedule. These interventions settle ten more of the initially ambiguous finite sizes. With two extra bits the cost in units of $2^n$ must be at most four. The best current lower and upper values are approximately $3.9831,4.0493$ at $n=40$ and $3.9662,4.0386$ at $n=48$.

## What survives transfer

The simultaneous tree and the separated cases transfer vertex counts to all product sizes. Binary labeling adds a scheduling question. Unbalanced fibers can force immediate delivery of the full terminal budget. Conversely, prefix choice informed by other boards and a later change of orientation can release an entire bit. The letter count, the right to stop, and the number of independently available clocks must stay visible.

The remaining cases need either more efficient assignment of early orientation words or a stronger joint constraint on their future extensions. Equal and biased independent placements of each free letter were tried on the residual cases without closing those two gaps. Neither the integer assignment search at four nor the tested families of translations optimize over every legal continuation. Return the cube estimate to other face-completion menus, retaining a direct check that every allowed prefix shares its actual earlier motions.
