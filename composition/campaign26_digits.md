# Campaign XXVI · The cost of keeping a choice available

20 December 2026 · [Assignment](campaign26_plan.md) · [Frozen choices](twentysix/protocol_digits.md) · [XXV controls](campaign25_digits.md) · [Tests](../test_composition26_digits.py)

**The smallest positive-insertion controller for union menu two has 17,216 states.** A state reached in two different histories can carry both only if every continuation has compatible requirements. Thirty-two specific continuations force an additional state each. A matching construction shares the same 32 states among 160 earlier decisions.

| ID | Outcome | Evidence |
|---|---|---|
| `union` | Exact menu two and a tighter sum of bounds on all 24. | [Obstructions](twentysix/union.cpp), [controller search](twentysix/rectangles.hpp), [verifier](twentysix/union.py), [certificates](../artifacts/campaign26/union.json) |
| `rdic` | The 113 exact forty-row supports have worst fresh question fee 47 for the first action. Of the other 132, 96 admit a one-row exchange. | [Weighted search](twentysix/rdic.cpp), [policy replay](twentysix/rdic.py), [trees](../artifacts/campaign26/rdic.json) |
| `faces` | Worst bit revision costs 17 at eight and 30 at sixteen separately. Respecting both levels in the same policy forces 18 at eight. | [Minimax](twentysix/faces.py), [assignments](../artifacts/campaign26/faces.json) |
| `digits` | The first strict sextuple can survive 32 more deletions. There are exactly 87 maximum sets per marking. | [Search](twentysix/digits.cpp), [literal calculation](twentysix/digit_verify.cpp), [projection](twentysix/digits.py), [winners](../artifacts/campaign26/digits.json) |
| `incidence` | Final ties survive a third column. Every minimum across the seven affected charts is unique. | [Signed cubes](twentysix/incidence.py), [all supports](../artifacts/campaign26/incidence.json) |
| `harmonics` | Degree one distinguishes every price class in all 2,020 six-position backgrounds. Two digit markings agree on every signed error yet 181 pivot choices change. | [Conditional sums](twentysix/harmonics.cpp), [wire and digit samples](twentysix/harmonics.py), [spectra](../artifacts/campaign26/harmonics.json) |
| `paths` | Repetition four temporarily restores a cheap single probe. From five on exactly 320 mixed pairs suffice and no single does. | [Lower envelopes](twentysix/paths.py), [paths](../artifacts/campaign26/paths.json) |
| `exchange` | One placement separates at free length two and physical length three. The delayed physical example requires 30 steps on a labelled legal return. | [Products](twentysix/exchange.py), [all witnesses](../artifacts/campaign26/exchange.json) |

## Condition a source on its insertion history

Use the [XXV positive-insertion alphabet](campaign25_digits.md) with fourteen available slots, twelve source choices, a resettable last-slot alias and a choice of depth two or three at the reading. Choose slot 12 or 13 to minimize the absolute signed error. Either action is valid in a tie. Under the alias both actions always tie. In a controller the two depth answers can be stored together and the alias needs no additional state. A source change overwrites the current source, preserving the mask. Insertions take union. The result allows the machine to retain the order of earlier operations.

Let $W$ be the old set of 4,058 pairwise incompatible masks. A pair is incompatible if a common insertion suffix followed by a common source setting forces opposite answers at one depth. For a mask $m$, draw an edge between two sources when some common insertion suffix, **without** resetting the source, forces opposite answers. Write $G_m$ for this graph and $\chi_m$ for its chromatic number. Arbitrarily choose a history for each source at $m$. Equal machine states give a proper colouring of $G_m$. Different masks of $W$ must use disjoint states even when the histories are chosen differently. On menu two their chromatic numbers sum to 17,184.

### A stronger lower bound

For an extra mask $x$ compatible with exactly one $y\in W$, test whether a state holding two sources $i,j$ at $x$ can also be one of only $\chi_y$ states at $y$. Adjoin a vertex to $G_y$. Connect it to every source $k$ at $y$ for which either $(x,i)$ or $(x,j)$ conflicts with $(y,k)$ under a common insertion suffix. If the augmented graph requires more than $\chi_y$ colours, put the edge $ij$ in $E_x$. The calculation enumerates suffix masks outside $x\cap y$ and tests all possible colours recursively, with the added vertex in colour zero.

Now take $m\in W$ strictly contained in $x$, different from $y$, with
$$
\chi(G_m\cup E_x)>\chi_m.
$$
At least one of the following must hold.

1. The histories at $m$ occupy more than $\chi_m$ states.
2. The histories at $y$ occupy more than $\chi_y$ states.
3. A state at $x$ is outside the states for all masks of $W$.

Indeed if $m$ pays only $\chi_m$, some pair in $E_x$ shares a state at $m$. Apply the same suffix inserting $x\setminus m$. The resulting state cannot belong to another mask of $W$ except $y$. If it does belong to $y$, colouring the added vertex with that state violates the tested bound unless $y$ has paid extra.

The 32 rows in `rows[2].claims` have disjoint $m,y$ and pairwise incompatible $x$. Thus their excess charges are distinct, including in the third case. The first row uses $(x,y,m)=(11437,11429,11433)$, raising the last graph's requirement from three to four. The calculation checks 5,255,072 common suffixes here. When applying the test to other menus we exclude previously charged endpoints and demand incompatibility with every added member of the old two-mask blocks as well. This protects their lower bounds.

### A matching controller

Retain the [old mask representatives and source partition](../artifacts/campaign25/union.json). On 160 representative classes the old partition has one more part than the graph of its unique member of $W$ requires. Join the parts containing source 0 and source 9 on these classes. At certain destinations the coarser choice needs a state valid only on part of the representative's mask family. Add one such state at each of 32 representatives. Its source mask 639 means sources 0 through 6 and 9. For example at representative 5165 it serves physical masks 1069 and 5165, out of six masks in that fibre. Close these masks under every required insertion.

Each controller state is described by a rectangle $X\times S$ of possible masks and sources. The verifier checks that the two output bits can be fixed without any conflict over the whole rectangle. For every insertion $b$ it requires one destination rectangle containing
$$
\{m\cup\{b\}:m\in X\}\times S .
$$
Choose the first such destination in archive order. For a reset use the full ordinary fibre at the same representative and the part containing the new source. Start in the ordinary rectangle of the initial mask and source. These choices prove deterministic implementability by induction. They allow overlapping rectangles. The upper bound is $17,344-160+32=17,216$.

### All menus

In a supplemental search try each pair of sources and four fixed responses to conflicting read bits. Within a mask fibre consider joining the two old source parts. Exclude masks where either part requires an opposite bit to the selected response at a disputed depth. Remove masks whose insertion supersets have been excluded. Gain one state when every mask of the fibre survives. From those full mergers propagate only reachable masks into affected partial fibres and pay for one rectangle per nonempty such destination. Greedily combine profitable plans with disjoint full mergers in each source partition. Validate the entire resulting policy independently. The common response rule by itself gives 17,280 on menu two. Its dedicated construction above permits different responses in different fibres.

| Menus | New lower | New upper |
|---|---:|---:|
| 0 | 9,153 | 11,283 |
| 1, 5 | 6,796 | 7,920 |
| 2 | 17,216 | 17,216 |
| 3, 4 | 9,153 | 11,282 |
| 6 | 5,015 | 5,698 |
| 7, 11 | 6,408 | 7,322 |
| 8 | 1,800 | 2,204 |
| 9, 10 | 5,014 | 5,698 |
| 12, 15, 16 | 3,527 | 3,955 |
| 13, 17 | 4,598 | 4,954 |
| 14 | 3,904 | 4,644 |
| 18, 22 | 1,872 | 2,224 |
| 19, 21 | 2,415 | 2,613 |
| 20 | 11,964 | 13,854 |
| 23 | 2,415 | 2,853 |

The sum of separate minima lies in **134,560 through 153,643**, improving 134,396 through 154,053. The remaining 23 separate gaps are open. Sharing state between different menus is outside this calculation.


## Retention and paid restoration

Recompute all common admissible masks from the two [XXV final pair-price tables](../artifacts/campaign25/rdic.json). The original enumeration of 3,922 adequate supports yields two profiles. The unchanged one contains physical row $(2,15)$, address index 15. The other profile omits it. For each of $\binom{47}3=16,215$ triples the hidden fourth lost address is one of 44 sorted alternatives. The available first actions restore one of the triple. After the fourth address is disclosed, allow the best remaining restoration separately under each price table for the **first** task. For **shared** recourse require the same second restoration for both tables. In a supplemental **fixed pair** task select the final lost pair from the three old and one future address before that disclosure, representing the latter by its role. This selects a common second restoration up to the as-yet unnamed address.

At each leaf the admissible action sets for the surviving futures must have a common member. Empty admissible sets cannot be fixed by measurements. At active set $S$, a question tests $X=S\cap M$ or $S\setminus M$, for $M$ one of six base equalities or five row-index bits. The [packing comparison](twentysix/packing.py) uses the same prices. Charge
$$
c(X)=|X|+3\,\#\{\text{bases in }X\}+1.
$$
After yes, further tests require a reset. After no, the new tested set is disjoint from $X$. Repeated testing of a predicate on the same path conveys no further information. With $r$ resets, depth cap $d$ and a nonterminal set, minimize
$$
c(X)+\max\{V(X,r-1,d-1),V(S\setminus X,r,d-1)\}
$$
over proper cuts. A terminal set costs zero even if a yes exhausted the allowance. Invalid nonterminal budgets are infeasible. Optimize first at depth eleven, then find the smallest cap giving that fee. Every stored tree is checked on the actual addresses. In `policies` the first index denotes profile, the second task. The rows contain the triple index and the trees for zero, one and unrestricted resets. A negative power of two denotes a leaf action. A missing tree means that reset limit is infeasible.

| Profile and task | Regret | Impossible even with disclosure | Nonconstant feasible tasks | Further failures without reset | Max fee with one reset | Max fresh fee | Sum fresh fees |
|---|---:|---:|---:|---:|---:|---:|---:|
| Unchanged first or shared | 0 | 0 | 261 | 11 | 65 | 47 | 4,904 |
| Unchanged first or shared | 63 | 0 | 255 | 10 | 65 | 47 | 4,740 |
| Changed first | 0 | 22 | 246 | 2 | 65 | 47 | 4,397 |
| Changed first | 63 | 2 | 255 | 10 | 65 | 47 | 4,760 |
| Changed shared | 0 | 180 | 185 | 2 | 65 | 47 | 3,212 |
| Changed shared | 63 | 59 | 246 | 10 | 65 | 47 | 4,503 |
| Unchanged fixed pair | 0 | 0 | 1,890 | 495 | 76 | 55 | 73,005 |
| Changed fixed pair | 0 | 180 | 1,710 | 396 | 75 | 55 | 65,779 |

On the 261 unchanged first-action failures alone, fixing the pair costs 11,272 fresh fees in total, agreeing with the other calculation. At either regret one reset suffices for every information-solvable task in the table. For the ten costliest fresh tasks in each of four panels, the `repetition` records upper bounds under one erased answer or one incorrect answer. Re-ask an erased question. For one incorrect answer read twice and break a disagreement by a third question. The fee is charged on the same prior until confirmation. For example triple 10,854 has costs 47, 62 and 109 under honest replies and these two robust procedures. These procedures give no optimality claim under errors.

Within the registered adequate-support family, unrestricted disclosure still excludes every changed support at both regret levels. Minimum retention therefore stays **40 with precisely 113 solutions** for the unchanged first or shared task with one or more resets. The other 132 minima recover the unchanged profile by adding row $(2,15)$ and 96 also admit an exchange at size 40, with 258 such exchanges altogether. Adding observations cannot substitute for retention here. Conversely even the unchanged profile does not make the zero-reset problem feasible on every triple.

## Revising first corrections at 4,259,863

Check the [XXV signed correction enumeration](twentyfive/faces.py) afresh, including both orders, 13,988 type pairs and all 30,641 signed lifts. The even column 4,261,015 cannot serve as a first singleton. The 166 pairs involving it remain outside any two-order finite bound. All other pairs retain every tied endpoint. The 166 ordinary types include self-pairs only when two distinct physical labels exist.

At eight a correction consists of one mask, at sixteen a pair of masks constrained by the first optimum and the minimum second lift. Restrict a final correction to an earlier chart by deleting the newly added bit, swapping the two new slots first when necessary. Charge the XOR with the issued correction, including the first slot. For two layers also record the union of the two XORs and the total newly set bits. The latter counts additions only.

For every endpoint and each order take the least charge over the available first choices. Minimize the maximum of the two charges over a **common** optimal endpoint. Reversing the inner maximum and minimum permits a different endpoint for each route. For a common first strategy, assign a variable to each singleton type. The allowed prefix pair at a proposed bound is exactly the relation of having at least one endpoint satisfying both charges. Intersect the two coordinates on self-pairs. The solver prunes unsupported values and branches on residual choices. All five objectives attain the individual maximum even under a globally fixed first strategy. Each objective is optimized separately. The independent replay verifies the stored assignments on every type pair.

| Modulus and revision charge | Worst common | Worst route-specific | Type pairs with strict common surcharge | One worst pair of types |
|---|---:|---:|---:|---|
| 8 changed bits | 17 | 17 | 2,574 | 32, 158 |
| 8 additions | 7 | 7 | 2,447 | 2, 157 |
| 16 changed bits | 30 | 30 | 651 | 1, 157 |
| 16 changed coordinates | 21 | 21 | 674 | 7, 141 |
| 16 additions | 15 | 15 | 526 | 1, 157 |

If the first corrections are externally supplied among the ties, allowing one final revision conditional on both first choices gives worst changed-bit costs 18 and 31. Committing to the endpoint before seeing those choices costs 18 and 32. The six bytes per feasible pair in `records` are common cost, route-specific cost, conditional revision, committed endpoint, number of common minimizing endpoints and the first such endpoint's index. They follow the [XXV answer order](../artifacts/campaign25/faces.json) after excluding the even singleton.

### A stricter compatibility question

After optimizing separately, require the same two-layer policy to serve both precisions. Every singleton and pair selected at sixteen determines its eight-level correction by forgetting the second layer. The five individual bounds in table order **cannot** coexist. The four type pairs $(13,161),(19,27),(31,104),(108,161)$ each force at least one excess. In particular every optimal lift of the last pair against every lifted singleton choice forces 18 revised bits and eight additions in the first layer. Re-solving all five inequalities with just these first two limits relaxed gives a global first choice and a common endpoint at every pair. The attained vector **$(18,8,30,21,15)$ is coordinatewise minimal**. This supplemental test is in `joint` and `simultaneous`. The latter contains the complete first assignment and one endpoint index per feasible pair.

## Depth-three survival after another deletion

The [XXV visit ledger](../artifacts/campaign25/digits.json) gives 592 strict depth-two and 480 strict depth-three visits across the original 672 edited paths. At deletion 20, use the 170 recorded depth-three winning classes on each of histories 10 and 60. The initial deleted pairs are $(14,78)$ and $(70,78)$. The first six representative bases are **25, 68, 70, 133, 208, 222**. A success here means arrival exactly at depth three on the joint sextuple and failure through three on every proper subset. It suffices to check all six five-subsets by monotonicity.

Original coordinates at a fixed endpoint are differences from a common root. Removing a nonroot kills its coordinate. Removing the root kills the all-ones vector on its group. The resulting simultaneous kernel is generated by the corresponding individual vectors, including the redundant last generator when an entire group disappears. This follows by requiring the values on the surviving points to be equal, up to a common translation. The signed difference map is surjective, so membership after projection can be tested by adjoining those vectors before projection. Reduce them using the original signed unit pivots modulo eight. Directions differing by an odd unit generate the same cyclic module.

For a signed row module $L$ and marked binary vector $h$, the depth-$d$ question is membership of $2^{d-1}h$ modulo $2^d$ in $L$ plus the projection kernel. After another deletion a successful membership stays successful. Thus earlier arrival of the sextuple or success of any five-subset permanently ends strictness. This justifies pruning every longer continuation after such a failure.

| Outcome | First sextuple, each marking | All 170, each marking |
|---|---:|---:|
| Still strict | 53 | 9,071 |
| Earlier full arrival | 20 | 2,695 |
| Still at three, a five-subset succeeds | 10 | 2,344 |

All 83 available deletions are evaluated, including three initially ineffective physical losses per marking. Forty-one generator groups suffice. A second calculation reconstructs the signed observations on every physical chart, eliminating in the unreduced ambient coordinates. It checks all $2\cdot83\cdot170\cdot7=197,540$ readings. The compressed `codes` stream orders first by physical address, then sextuple, then full and lexicographic five-subsets. Code 4 means absent through three.

The first sextuple can fail immediately, including at address 0. Taking each still-admissible label in ascending order retains 27 further deletions. The exact maximum is **32 physical deletions**, in **87 sets** per marking. It counts addresses even when the edited chart becomes unchanged. Each such set permits all $32!$ orders by hereditary success. One witness in history 10 is

$$
\{15,16,17,18,19,21,34,35,39,44,45,46,47,48,49,50,53,54,55,57,59,60,61,62,63,64,65,70,71,79,82,83\}.
$$

Branch on inclusion of a nonempty subfamily of a cyclic group or its exclusion. A direction already in every one of the seven modules remains redundant and may be left unrestricted. To bound remaining length, scan the surviving groups in decreasing multiplicity. Accumulate a disjoint block until it fails, charge at least its smallest multiplicity to exclusions, then restart from the current prefix. Prune only when even this upper bound falls strictly below the incumbent. If all remaining directions together are feasible, a selected group of size $w$ contributes $(1+z)^w-1$ and an unrestricted one contributes $(1+z)^w$. Sum terminal coefficients at the maximum degree only. Each marking uses 335,787 branch visits, 7,036,452 trial insertions, 167,380 pruned subtrees and 514 feasible terminal blocks. The cap of a million recursive visits is respected. Every prefix of the displayed longest path and of the greedy path is checked again by signed elimination. The archive retains all 87 maximum sets per marking with direct checks of every final chart.

**The maximum number of effective deletions is 17.** In each marked chart the 83 available addresses form three groups of size one, 32 of size two, four of size three and one of size four by endpoint. Extend any successful deletion set by removing the sole remaining address at every singleton endpoint, including newly formed singletons. This changes no loop. In a group initially of size $s$, write $e$ for effective losses and $p$ for physical removals after this completion. If two or more addresses remain then $p=e\le s-2$, and if none remain then $p=s$ and $e=s-1$. Either way $2e-p\le s-2$. Summing gives $2E\le P+3\le35$. Among the 87 physical maxima, 83 have 17 effective losses and four have 16, attaining the bound. Taking just the effective steps from a maximum realizes 17 without any ineffective step.


## Ordering and signing a third removed column

Start with the exact two-way ties of [XXV](../artifacts/campaign25/incidence.json). Keep the original charged signed pivots in their original order. Test each remaining physical address giving three independent losses. Check the six compositions of signed charts on every coordinate vector, and the directly observed rows at every corner. The previous acquisition controls remain 50, 71 and 1,130.

At depth $d$, put $q=2^{d-1}$. Write $2^{j_i}v_i$ for the original weighted pivots. Solve
$$
\sum_i a_i 2^{j_i}v_i=\sum_{h=1}^k b_h u_h \pmod q,\qquad k\le 3,
$$
over all coefficient tuples of the removed directions $u_h$. For each tuple subtract available pivots in descending leading-column order, one binary digit at a time. Divide the residual by $q$ and project its parity modulo the freely projected flag. The weighted coefficients at each digit are forced by independence. Every new direction in the projected flag occurs this way since its antecedent is a kernel combination modulo $q$. Reversing the sign of the third lift permutes the tuples by $b_3\mapsto-b_3\bmod q$. The resulting multiple of $q u_3$ leaves the projected residual unchanged. A second signed elimination verifies the correspondence on the actual successful solutions.

Group candidates by equal projected residual modulo the free flag. For a required jump of rank $r$ take all sets of $r$ independent classes. Union the selected pivot supports and remove strict supersets after each union over depths and over chart requirements. Each retained support is checked by projecting those original pivots, eliminating and adjoining the free prediction. Among the selected extensions no final jump at an individual depth exceeds one. The solver allows up to three. Every price below is a number of old pivot indices in this fixed representation.

| Quantity | Incidence | Digit |
|---|---:|---:|
| Initial tied stacks | 91 | 2 |
| Independent extensions | 7,302 | 156 |
| Tied final minimum | 6,646 | 118 |
| Both original supports still optimal at the end | 6,644 | 118 |
| Final set of optima exactly unchanged | 6,612 | 116 |
| At least one order reaches the final-only price | 7,302 | 156 |
| All orders reach that price individually | 5,397 | 106 |
| All orders share one final-only choice | 1,963 | 106 |
| Tied minimum with all seven charts charged | 0 | 0 |
| Sum of extra pivots for all seven charts | 9,977 | 230 |

Pairwise intersection of the six route-minimum families agrees with their whole intersection here. This equality is a finite observation. Each route uses its first two prefixes and the final corner. At centre 294,001 and bases $8,12,43,56$, extend $(0,2)$ by 4. At the final corner either pivot 9 or 15 suffices. Beginning with 0 forces 9, beginning with 2 forces 15. All six orders cost one each and the seven-chart minimum is the pair. Thus changing order can pick a different winner even when the cost is constant. Changing the sign cannot remove the obligation.

## How many observations detect an insertion?

Let $f$ be an integer reading, $h$ the present history and $T_i$ commuting idempotent insertions. For independent uniform binary future choices define
$$
B(h)=\sum_{S\subseteq[L]} f(T_Sh).
$$
A conditional sum forcing every choice in $J$ to one equals $2^{-|J|}B(T_Jh)$. Inclusion and exclusion on $J$ give all Walsh moments up to degree $|J|$ and conversely. The refinements thus start at $B$, adjoining the labelled successors of the previous partition at every degree. The current output is available separately. A second refinement begins with the literal current output, keeping every successor until stable. The stable classes distinguish precisely the possible future readings. The comparison uses future equivalence with the present output retained. Cost in literal steps is the longest shortest distinguishing suffix. Access to an entire degree is a distinct observation model.

### Six-arm wire catalogue

Reconstruct the signed cells $v_i=D_i-2C_i$ from every [XXV winning background](../artifacts/campaign25/wires.json). Each ideal includes the empty face. Its cell contributes negative excess, the six singletons positive excess and every higher face strictly negative excess. The full star has positive margin smaller than each singleton's contribution. Consequently every failure of price two contains all six singletons. No omission of one arm or alias of the last arm to its predecessor can fail. The checks bound the price above by three and below by two and exclude zero excess. Enumerate extensions of the star in increasing face order, retaining every necessary subface. The 81,769 violations across 2,020 backgrounds give **538 distinct labelled families**.

For positive insertions every ideal outside the downward closure of the violating histories has permanently safe price. Replace all such histories by one absorbing state. The largest of the resulting tables has 5,694 states. Evaluate the 63 independent future commands by successive updates $B\leftarrow B+B\circ T_i$ with the prior values frozen for each update. Calculations use unsigned 128-bit sums on outputs vanishing in the absorbing state. Price minus two and the sign of excess are affinely equivalent. At a violation test every principal insertion attaining safety and charge the number of newly occupied physical cells. Record the cheapest cost, first minimizing face and full mask of tied face labels, with zero in an already safe state. These are physical insertion choices. The digit experiment below instead charges signed pivot support.

| Observable | Literal depth 3 | 4 | 5 | 6 | Conditional degree |
|---|---:|---:|---:|---:|---:|
| Price or sign | 12 | 362 | 918 | 728 | 1 throughout |
| Cheapest repair cost | 13 | 361 | 918 | 728 | 1 throughout |
| First cheapest face | 31 | 364 | 899 | 726 | 1 throughout |
| All tied faces encoded as a mask | 40 | 356 | 898 | 726 | 1 throughout |

The first price increase **from the empty face** can be sooner. Any maximal face in a destination ideal must be explicitly inserted, and inserting just these faces attains it. The minimum over violating destinations is three on 49 backgrounds, four on 354, five on 891 and six on 726. The first family has only the star as a violation. Its price profile has 65 future classes and requires six literal steps to distinguish every pair. The first seven-position witness supplied by [the wire panel](twentysix/wires.py) has excess 1,003,378,917,096,108. The singleton-only alphabet has 128 histories, first conditional degree one and literal distinguishing depth six. Fifteen of its doubletons preserve the violation. This last control does not enumerate every seven-arm ideal.

There is also a direct calculation for the **magnitude with sign** of the excess. For a nonempty cell $i$, let $r_i$ count future commands that insert it. Its expected contribution from an absent cell is $v_i(1-2^{-r_i})$. Thus the difference in average when forcing a principal insertion at $j$ equals
$$
\sum_{i\subseteq j,\ i\notin h} v_i2^{-r_i}.
$$
Möbius inversion recovers every missing nonzero cell from these first-order readings. This applies to the actual alias by counting all commands mapping to each physical face. For every nominal background the archive supplies two different equal-current, equal-mean ideals separated by a single command. For 2,016 aliases it supplies such pairs too. For aliases 2, 763, 787 and 1697 the [independent test](../test_composition26_digits.py) checks all 7,580 physical ideals and finds an injective pair of present excess and unconditional average. Their exact degree is zero with the present reading available.

### Send the editable arms to the digit stacks

Retain the mandatory observation bases. Treat the six representative classes of each winning sextuple in order as six independent insertion addresses. The alias maps the last to the preceding physical class before observing rows. For each of 4,595 distinct physical subsets per marking compute the signed flags before and after deletion 20, the marked arrival and the arrival predicted by projecting the old flag. Compute the least support of weighted old pivots for the missing part by the same kernel calculation as in the incidence panel. All 10,880 indexed subsets per marking have a unique cheapest support, including empty support where no correction is needed.

For the conditional union fix the mandatory observations. For a subset $M$ let $s_M$ be the dimension of the span of the separately conditioned one-arm flags, and $t_M$ the true simultaneous dimension at depth three. The empty subset uses the mandatory flag in both cases. Sum
$$
\sum_{L\subseteq M}(-1)^{|L|}\bigl(2^{w-s_L}-2^{w-t_L}\bigr)
$$
at width $w=43$. This is the substituted simultaneous union minus the one using the separate flags. The six command bits determine which such terms are editable. Descriptive signs are compared to actual costs at the same physical address.

* Nominally all 170 sextuples first succeed at the full face. All 170 need degree one for arrival, for the signed error and for its sign. For the alias, arrival is constant and signed error or sign requires degree one on 32 menus.
* On the full face, ordinary projection misses the arrival on 121 sextuples. Signed error is positive on 101 of these and negative on 20. The 49 correct projections split 32 and 17 by the same signs. Thus sign alone does not identify a missing pivot.
* Nominal degree one is needed on 121 menus for correction cost, first correction and the tied-answer code. The other 49 have degree zero. Under the alias these counts are 22 and 148. Pooling nominal and alias histories for each sextuple keeps the nominal degree counts for each of the seven readings.
* Both markings agree on every arrival, prediction and signed error. They disagree on 181 minimum support masks, including 168 differences in cardinality. The first full sextuple has error 4,096 on both charts. Mask 1,701,778,588 of cost 16 becomes 1,701,778,460 of cost 15. The first wire's six one-arm omissions restore safe price. On the digit side all six are tied for cheapest correction in 100 cases, five tie in 18, and four tie in 52. Of 2,550 transferred doubleton terms, three are nonzero and none requires a paid pivot.

The [previous five-position and quartic calculations](campaign25_digits.md) are replayed in full, including 521 backgrounds and 56 violations on the first. The six-arm observation model allows only positives during the future test. Clearing a face during the future can separate histories currently pooled in the safe class and requires a different calculation.


## Repetition can restore a single probe before removing it again

Keep all six [literal grid assignments](../artifacts/campaign24/grid.json). For a tree $v$ and a fixed root $r$, let $C(v)$ be its contraction rule count and $D_r(v)$ the cost of installing it along a cheapest directed rotation path. The objective at $n$ positive integer repetitions is $nC(v)+D_r(v)$. Reuse pays for travel once. Removed tables cost zero. Each rotation costs one plus the number of mixed clades in the symmetric difference and the two newly installed table sizes. The [XXV reconstruction](twentyfive/paths.py) checks every coefficient and the dense-cost control.

For each of 429 trees intersect its 429 weak linear inequalities against all competitors, using integer rounding. Keep all endpoints of ties. The resulting intervals give eleven ranges of repetitions, with the last beginning at 33. At each range test all fourteen marked walks and 256 boundary observations individually, then every walk-boundary pair. Within every group of equal readings require an actual common minimizing tree. A boundary costs one, a walk one plus its mixed-clade changes with connectors. The table gives minimum worst observation costs. Each row permits a separate policy at each horizon.

| Repetitions | Root 0 | Root 428 | Outcome |
|---|---:|---:|---|
| 1 | 0 | 0 | Starting tree common |
| 2 | 10 | 6 | From 428 a four-class reading works |
| 3 | 10 | 10 | Only the 320 placement-identifying mixed pairs |
| 4 | 1 | 1 | 21 and 26 single readings respectively |
| 5 and above | 10 | 10 | Only the 320 placement-identifying mixed pairs |

This statement means one of those 320 pairs must be chosen from the tested probes. Each of the 320 works by itself. Walk 5 and boundary address 5 cost at most 10, totalling 48 across the six assignments in the eventual range. The walk index starts at one, the boundary index at zero. Reflecting the actual probes exchanges the two first thresholds, preserving the eventual threshold of five. Supplying the selected tree without travel recovers the pure rule comparison.

Every tight incoming edge is stored. Distances satisfy the directed inequalities and the tight predecessors generate every shortest path. Across both roots we check 66,810 paths comprising 461,606 moves. Pair each with the first shortest path to its endpoint and read the complete signed return in both sections and their mirrors. The five substitutions include the inverse change of section. All transport tests pass. Returning by an arbitrary other shortest path follows by composing one checked loop with the inverse of another, since the identical reference path cancels. This covers 1,696,474 unordered path pairs.

## When a free discrepancy cannot be observed yet

Reconstruct the 103,781 deduplicated placements on the [XXV two-stage exchange](campaign25_digits.md). With both signed alphabets use the common-coordinate reduced products. If $P,V$ are the two pulled-back projections, let
$$
G_t=(I+tV)(I+tP),\qquad H_t=G_tG_1^{-1}.
$$
The free alphabet applies either $H_2$ or $H_4$ to one block and measures the rank of the product minus the identity. Physically, each of nine Fourier labels $(a,b)\in\mathbb F_3^2$ is updated by a common signed letter. Letter $\pm1$ reads $H_{2^b}$ and sets $a\gets a\mp b$. Letter $\pm2$ reads $H_{2^a}$ and sets $b\gets b\mp a$. The reading is the **sum** of the nine ranks. Omitting identity steps in any one block proves a free-length lower bound. Cyclic rotation of an invertible product preserves its measured rank, so the 56 multisets of cyclic schedules in the [earlier search](twentyfive/exchange.py) suffice through physical length six. Direct checks on the full operators preserve the swap control 36 versus 38 and the square control 18 versus 15.

| Free length | First signed length | Placements |
|---:|---:|---:|
| 2 | 2 | 33,514 |
| 2 | 3 | 1 |
| 3 | 3 | 1,045 |
| 6 | 6 | 211 |
| 7 | 7 | 5 |
| 28 | 28 | 22 |

The excluded 14,449 already differ in initial character data. Of the rest, 54,033 orthogonal cases, four identical reduced pairs and 497 further cases covered by 40 invertible intertwiners retain all-length agreement. All old conjugacies and four delayed pair proofs replay. Carrying the intermediate label coherently gives identical corrected operators by $V=P$.

The **unique strict example** uses anchor index 1, the subspace on coordinates 442 and 774, and line index 40, the signed circuit $(2,10,19,-57,-12,-2)$ with last-coordinate dual. Add the line at both stages. The free schedule $(1,1)$, denoting $H_2$ twice, gives ranks 6 and 5. All four signed single letters give 36 on both sides. All sixteen two-letter words give 24 on both sides for the same axis or 44 on both for different axes. These twenty equalities and the separating word $(1,1,1)$ with ranks 33 and 36 are verified by direct sparse multiplication. Of 64 signed triples exactly 48 separate. The obstruction at length two is cancellation in the sum of character ranks even though a block can already see a discrepancy.

### Impose legal returns

Use the 264 [target actions](../artifacts/campaign24/targets.json) with their actual endpoints, permutations and inverses. They form 66 directed four-cycles. This transfer deliberately fixes a labelling convention. Starting at the least vertex in each cycle, give the forward edges labels $1,2,1,2$ and the reverse edges the corresponding negative labels. A step costs one. The target permutations test legality and their composition at a return. The second operator is evaluated on the resulting signed word. Reversal changes the shear of the label while retaining a nontrivial block reading. The two operator systems have different composition laws.

| Placement | First legal discrepancy | First discrepancy returning to the start | Shortest separating returns per start |
|---|---:|---:|---:|
| Unique gap | 3 | 4 | 6 |
| First delayed pair at 28 | 28 | 30 | 1,760,040 |

For the first row enumerate the complete paired states by breadth first search. From the least vertex the word $(1,2,-2)$ gives 43 and 44, while $(1,2,1,2)$ returns with 47 and 48. In the delayed row a direct product search was expensive. Search instead on the vertex, one current Fourier label and an ordered pair of reduced error products, starting from all nine labels. A separating aggregate requires at least one differing summand. In this example the first return with a differing summand has length 30. The search has 55,506 recorded single-label states through that level for either starting parity.

Trace the tight predecessor graph backwards from **all** such shortest summand discrepancies. Along a common word retain the tuple of still-active character states, with multiplicity, discarding characters whose prefixes cannot reach a shortest discrepancy. Count words by this tuple. A discarded term contributes zero to the difference by the single-label lower bound. Sum the signed differences at the leaves. There are 50,369 noninitial tuple states across the layers and all 1,760,040 candidate words survive cancellation. A representative gives 38 and 39. Rotate the start by two to recover the other two vertices. Every displayed return composes to the identity on the target permutations at all 264 starts.

The [knot pilot](campaign26_knots.md) has its own continuation alphabet. A two-letter separating pure continuation there is measured in braid operations. Both calculations show why the allowed closing operations must be part of a first-separation statement. Their numeric distances count different operations.

## Reproduction and limits

Run from the repository root with the archived campaigns through XXV and a C++17 compiler.

```sh
for panel in faces digits incidence paths exchange rdic harmonics union
do
  python -B -m composition.campaign26 "$panel" --seconds "/tmp/$panel-seconds.json" > "/tmp/$panel.json"
  cmp "/tmp/$panel.json" "artifacts/campaign26/$panel.json"
done
python -B -m unittest -v test_composition26_digits.py
python -B -m composition.frontier
```

Every panel matched byte for byte on a second run. Wall times include compilation and differ with concurrent load. Peak resident memory in KiB was measured during replay by separate `getrusage` calls for the Python process and its children. The child figure can include the compiler.

| Panel | Archived seconds | Python KiB | Child KiB |
|---|---:|---:|---:|
| Faces | 14.84 | 60,492 | 0 |
| Digits | 65.65 | 31,376 | 189,060 |
| Incidence | 351.50 | 100,328 | 0 |
| Paths | 20.26 | 43,404 | 0 |
| Exchange | 120.78 | 111,836 | 0 |
| RDIC | 68.79 | 63,180 | 175,108 |
| Harmonics | 223.39 | 142,868 | 156,028 |
| Union | 57.84 | 85,996 | 260,992 |

The complete reported claims concern the finite menus, signed pivot frames, operating alphabets and prices specified above. The accompanying checks are executable evidence. They are separate from the mathematical arguments.

## What are the new deep connections between the recurring lines that the past campaigns revealed?

1. **A paid state can be forced by someone else's continuation.** The extra 32 states on menu two arise from obligations on other masks. The 22 and 180 impossible restoration cases instead fail within a single future. For XXVII use the augmented graph test on menu eight, whose improved upper bound still exceeds its lower by 404. Permit two compatible destination owners and search for the smallest source set forcing a surplus across either owner. In reverse construct a joint controller on the RDIC triple histories with the same base/bit prices. Supply a surviving address set and the remaining admissible actions, then require a common suffix policy whenever those data agree despite different remaining reset counts. Ask which histories must stay separate to preserve the one-reset guarantee at fee 65. Retain the 113 supports, all impossible triples, all 24 union bounds and the 17,216 controller.
2. **A common minimum can constrain the coarser precision.** The simultaneous face vector forces 18 changes where the independent optimum was 17. On 3,434 incidence cubes every route attains the best price but the routes share no cheapest choice. Apply the face compatibility constraints to the six route menus on those cubes, replacing the seven-chart bill by the fewest conditionally issued alternatives. In reverse add a third distinct face type to the four exceptional pairs. Require consistent choices at all singleton and pair charts and measure exactly the first unavoidable additional bit, retaining the even-singleton obstruction.
3. **A low harmonic degree can conceal a change of signed support.** The 181 mismatches of correction masks survive identical arrival, prediction and signed union data. Move all 170 classes to the 83 further deletions per marking, using the survival table as a control. Find the smallest labelled pivot readings needed alongside degree-one sign to recover a cheapest correction. In reverse test the six-position wire classes with deletion as well as insertion, starting with the 49 backgrounds reaching price three in only three steps. Require agreement with the old positive controller on its alphabet. Carry both markings, the first 87 maximum families and the earlier quartic controls.
4. **For a sum of local readings, shortest legal paths can cancel.** The free length-two witness fails after summation. The delayed return at 30 loses no words. Constrain the signed probe by the actual tight directed rotations between the six placement optima at repetitions 2, 4 and 5. Compare earliest differing component, aggregate and legal return using the shortest-prefix method. In reverse use the placement partitions from those words as additional priced probes. Test whether any gives a strict improvement on the 10-unit mixed observation without destroying the one-unit horizon at four. Preserve both roots and reflection. In the knot comparison require a separate proof that a proposed signed word corresponds to an allowed closure before transferring any distance.
