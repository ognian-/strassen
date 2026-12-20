# Campaign XXIV · Signed witnesses, first appearances and delayed decisions

The [scope](campaign24_plan.md), [arithmetic controls](campaign24_eto.md) and [sampling protocol](twentyfour/protocol_history.md) fix the questions and record follow-up runs. All empirical claims here concern the specified finite instances. The endpoint and first-appearance proofs below have broader ranges. The pricing and execution minima always refer to the displayed action sets.

## Two translated endpoints

[Jet calculations](twentyfour/jets.py) · [Coefficients, Smith exponents and edit records](../artifacts/campaign24/jets.json) · [Single endpoint in XXIII](campaign23_history.md#marked-thresholds-can-skip-arbitrarily-many-exponents)

Set $j=3^s$ with $s\ge1$. Work through degree $j$ in
$$
g=(6-aX)^j(6-bX)^j,\qquad
g^{-1}=\sum_i 6^{-2j-i}S_iX^i,\qquad
S_i=\sum_{h=0}^i c_h c_{i-h}a^h b^{i-h},\quad c_h=\binom{j+h-1}h .
$$
For $p=2,3$ the least exponent clearing the inverse locally through degree $t$ is
$$
E_p(t)=\max_{0\le i\le t}\{2j+i-v_p(S_i)\}.
$$
The inverse of the lower triangular multiplication matrix consists of translates of its first column. Clearing that column thus clears the full inverse, so $E_p$ also gives the largest local Smith exponent. The smallest positive integer simultaneously clearing the coefficients is $C=2^{E_2}3^{E_3}$. Its uniqueness here refers to the least positive choice.

**Jump theorem.** For arbitrary integral $a,b$,
$$
E_3(j)-E_3(j-1)=(s+1)\mathbf 1_{3\nmid a+b},\qquad
E_2(j)-E_2(j-1)=\mathbf 1_{2\nmid a+b}.
$$
The second identity holds at every odd $j\ge3$. Both exponents on either side of the jump are unchanged by independently altering $a,b$ by multiples of six.

**At three.** For $1\le i\le j$, $v_3(c_i)=s-v_3(i)$ by taking $j/i$ out of the binomial and comparing $j+h$ with $h$ for $0<h<i$. For $0<i<j$ this bounds $v_3(S_i)$ below by $s-v_3(i)$. In each summand at least one of the positive indices has valuation no larger than $v_3(i)$. Since $v_3(i)=v_3(j-i)\le j-i-1$, the previous exponent is at most $3j-s-1$. At $i=j-1$ all interior terms are divisible by $3^{s+1}$, and $a^{j-1}+b^{j-1}$ is a unit whenever at least one endpoint is a unit. This proves equality in that case. Two nonunits give $E_3(t)=2j$ throughout.

Now $S_j\equiv a+b\bmod3$. To control the cancellation when $3\mid a+b$, write $M=a+b$ and expand $(1-MX+abX^2)^{-j}$. Its degree-$j$ terms are
$$
c_{h+l}\binom{h+l}{h}M^h(-ab)^l,\qquad h+2l=j.
$$
Here $h$ is positive and odd. For $h<j$ we have $v_3(h+l)=v_3(h)$, so each valuation is at least $s+h-v_3(h)\ge s+1$. The last term $M^j$ also qualifies. This proves the claimed zero jump.

**At two.** For odd $j$ put $\alpha=v_2(c_j)=\operatorname{popcount}(j)-1$ by the factorial valuation formula. With exactly one odd endpoint take it to be $a$. For $0\le r\le j$,
$$
v_2(c_{j-r})\ \ge\ \alpha-\lfloor r/2\rfloor.
$$
Indeed $c_{j-r}/c_j$ has numerator the $r$ consecutive integers ending at $j$, and denominator the $r$ ending at $2j-1$. The even denominator factors, after one division by two each, are a subset of the numerator factors. At $r=2$ the bound is exact. In $S_{j-r}$ the term containing $b^l$ has valuation at least $\alpha-\lfloor(r+l)/2\rfloor+l$. At $r=0,2$ the leading term $l=0$ uniquely attains the bound. Therefore $E_2(j-1)=3j-\alpha-1$ and $E_2(j)=3j-\alpha$.

Both even endpoints give $E_2(t)=2j$. For both odd, use the quadratic expansion again. At degree $2d$ the $h=0$ term has valuation $v_2(c_d)$. Relative to it, every $h=2r>0$ term has valuation at least $2r-v_2((2r)!)>0$. Indeed the coefficient ratio before powers of $M$ and $-ab$ is the product of $r$ consecutive integers beginning at $j+d$ and $r$ descending from $d$, divided by $(2r)!$. At degree $2d+1$ the corresponding odd term is multiplied from its even predecessor by $M(j+d+r)/(2r+1)$. It is divisible by one further power of two. Thus the even degrees alone determine the maximum, and there is no jump at odd $j$.

**Tests and the tower.** For each $j=3,9,27$ use all 64 ordered pairs from $\{-2,-1,0,1,2,3,4,7\}$. Independent Smith elimination modulo $p^{3j+2}$ checks both thresholds, the determinant exponent and truncation one below the last threshold. The driver also appends explicit cap rows for $j\le9$ and for the equal controls. Integer convolution checks $g(Cg^{-1})=C$ modulo $X^{j+1}$. Each size has 44 nonzero jumps at three and 32 at two. At $(1,1)$ the three-adic transitions are $7\to9$, $24\to27$, $77\to81$. Changing to $(1,-1)$ keeps the left endpoints and erases all three jumps.

The exponent is stable under next-digit edits, yet the normalized inverse need not reduce to the old normalized inverse. Change $(a,b)$ by $p^k(u,v)$, $1\le k\le3$, with $u,v$ digits. Compare $p^{E_p(j)}/g$ modulo $p^k$ with the reduction of its new value computed one digit higher. At three there are 104 mismatches for equal digits and 208 for unequal digits at each size. At two the equal count is 24 each time, the unequal counts are 96, 192, 96. For example $j=3,a=b=-2,p=2,k=1$ gives $(1,0,1,0)$ initially and $(1,3,2,2)$ modulo four after digits $(0,1)$. The forward polynomials still agree modulo two. These failures concern the canonical normalized coefficients. A forward congruence alone allows other solutions.

## Reconstructing the separate changes

[Witness driver](twentyfour/witness.py) · [Exact matrices, menus and reverse tests](../artifacts/campaign24/witness.json)

For those same endpoints take columns $A,B$ of partial derivatives of $6^{3j}/g$ in degrees 1 through $j$. A second calculation verifies $g\,\partial(6^{3j}/g)+(\partial g)(6^{3j}/g)=0$ by integer convolution. The first entries agree at $j6^{j-1}$. The second entries differ by $j(a-b)6^{j-2}$. Over the rationals the two lines have one dimension of overlap precisely at $a=b$. The pooled change then needs one further scalar to recover both terms unless the amplitudes are promised equal. With equal amplitudes the pooled first entry determines the change even there.

Use both the raw columns and their quotient by the greatest common divisor of **all** entries. This second experiment changes the measurement scale. A common factor may be a nonunit. For $q=p^k$ suppose the pooled vector $Au+Bv$ is known. The desired outputs are the summands, which may themselves fail to identify $u,v$. A separate reading at row $i$ gives $(Au)_i$, sufficient also for $(Bv)_i$. Define
$$
e_A=\max(0,k-\min_i v_p(A_i)),\qquad e_B=\max(0,k-\min_i v_p(B_i)).
$$
The log base $p$ size of the ambiguity is
$$
\ell=e_A+e_B-\sum_h(k-d_h),
$$
where $d_h$ are the capped Smith exponents of $[A\ B]$. For repeated amplitudes replace the first sum by $\max(e_A,e_B)$ and the matrix by $A+B$. This follows by counting the separated image and its homomorphism onto the pooled image. The kernel projects injectively onto a subgroup of the cyclic image of $A$ because its right entry is minus its left. When $\ell>0$, any coordinate of minimum valuation is injective there. Every other coordinate kills the element of order $p$, as does lowering the reading precision by even one digit. This identifies **every** optimal row, including when a single row must serve two primes. If the two required sets are disjoint, exactly two rows are necessary.

Each panel includes $3\cdot64\cdot3=576$ combinations of size, endpoints and cap. The driver checks every separated residue pair over each local ring, and recombines representatives for the common signed input $(-7,11)$ or $(-7,-7)$.

| Scale | Input law | No row | One row | Two rows |
|---|---|---:|---:|---:|
| Raw | Independent | 396 | 149 | 31 |
| Raw | Repeated | 488 | 88 | 0 |
| Common divisor removed | Independent | 114 | 357 | 105 |
| Common divisor removed | Repeated | 360 | 216 | 0 |

For $j=3,(a,b)=(-2,2)$ the primitive columns are $(9,-3,4)$ and $(9,3,4)$. At cap one, either of the first two rows works at two and only the last works at three. This is a rationally independent pair. Two independent local one-row answers cannot share an address.

**Back to actual edits.** With normalized columns and $N=6^k$, iterate all next-digit pairs in $\{0,\ldots,5\}^2$ and the six equal pairs separately. Predict $C/g_{a+Nu,b+Nv}\bmod N$ through degree $j$. The pooled tangent alone fails on 24 panels of each law. Adding the full optimal separation menu succeeds on all of them. One row always suffices in these 48 failures if predicting the resulting jet is the only goal. In the example above $(0,2)$ and $(1,1)$ give identical pooled tangents but different lifted jets. Row one suffices for this prediction. In reverse the lifted jet alone fails to predict both normalized tangent contributions on every independent panel and 555 repeated panels. These last statements concern finite digit sets, with counterexample digits stored in the archive.

**Support control.** The diagonal matrix with entries 2 and 3 admits diagonal rank-one lifts separately at two and three. Modulo six both diagonal entries must survive. With free off-diagonal entries the least maximum absolute entry for a rank-one lift is nine. Exhaustion by height finds four at nine, including $(-4,-6,-6,-9)$ in row order. The earlier $(8,6,12,9)$ is checked directly as well. These are ranks over $\mathbb Q$ of integer representatives.


## First-appearance order at four labels

[Pascal driver](twentyfour/pascal.py) · [Probe schedules and planner bills](../artifacts/campaign24/pascal.json) · [Three-letter theorem](campaign23_history.md#first-appearances-in-repeated-words)

Use positive multiplicities $n_a$ on four letters. A coefficient is constant on each of the 24 orders of first appearance. A transverse observation selects positions, specifies their letters and sums the coefficients over words satisfying those specifications. The threshold is the least number of selected positions per reading that suffices to recover the entire coefficient vector over $\mathbb Q$. Fewer positions can be simulated by summation.

**The threshold is two for every unequal content and three for equal content.** The one-position matrix has rank at most 18. The bound is attained at $(1,2,3,4)$.

For the upper bound in the unequal case, observe the first position $a$ and any one of the next three. Conditional on $a$, erase its other occurrences. The first-appearance order of the remaining three letters is preserved. The erased copies occupy a uniformly chosen set of positions among the remaining slots, independently of the shorter word. Consequently observations of $b\ne a$ in positions 2, 3, 4 recover the three corresponding single-position counts in the shorter word by an invertible triangular system. At position $h+1$ only positions through $h$ in the shorter word can contribute, and putting no filler before this slot gives a positive diagonal entry. The three-letter theorem now determines the six prices starting with $a$ unless the other three counts are equal. At most one starting letter is exceptional. In that case subtract contributions of known starts from the observation prescribing two distinct other letters $b,c$ in positions 2 and 3. Only the order $abcd$ remains, with positive multiplicity. For equal counts a transposition of two labels outside the specified letters cancels the alternating sign of the appearance order on every two-position observation. Three specified initial letters isolate one order, proving sufficiency.

**Why one position fails.** Weight each order $\sigma$ by its class size times its coefficient. To compute conditional single-position probabilities, assign independent rate-one exponential times to all copies and read the sorted labels. Their word is uniform, independently of the sorted times. Write $s_i=\sum_{h\ge i}n_{\sigma_h}$, and let $k$ be the index of $a$ in $\sigma$. Conditional on $\sigma$, the time of the first $a$ is a sum of independent exponentials with rates $s_1,\ldots,s_k$ by the exponential race of the four label minima. The remaining copies of $a$ have independent rate-one residual times. The expected sum of the Laplace factors $e^{-zT}$ over all copies of $a$, multiplied by $1+z$, is therefore
$$
H_a(\sigma,z)=(n_a+z)\prod_{i\le k}\frac{s_i}{s_i+z}.
$$
This represents precisely the single-position readings. Before multiplying by $1+z$, the transform of position $t$ is $\prod_{h=0}^{t-1}(N-h)/(N-h+z)$ with $N=\sum n_a$. These functions are linearly independent by their distinct orders at infinity.

Each column $H(\sigma,z)$ is bounded at infinity, has value $(n_a)_a$ at zero, and its coordinate sum is identically $N$. A singleton denominator cancels. Every surviving pole is simple and comes from a suffix set $S$ of size at least two. Its residue vector is supported in $S$ and sums to zero, contributing at most $|S|-1$ dimensions. Suffix sums are strictly decreasing within one order. Even when different sets have the same sum across orders, the termwise residue bounds still apply. The constants are determined by the value at zero and the residues. Thus the rank is at most
$$
1+3+4\cdot2+6\cdot1=18 .
$$
At $(1,2,3,4)$ the direct integer incidence matrix and the transform at $z=1,\ldots,9$ both have rank 18 by rational elimination. The driver compares every entry of those transforms against position counts on all 15 sorted contents through three as well. Label permutation covers the other ordered contents.

**A schedule with a reuse restriction.** Let one query return all 16 cells on a pair of the first four positions. No slot can be reused before reset. For a chosen pair family, recurse on the remaining pairs and the touched positions. For each next pair add one reset exactly when it overlaps the touched set, then update the set. An early reset on a disjoint pair can be postponed to the next overlap. Enumerate all 63 nonempty families. A full modular minor certifies full rational rank. All other ranks are recomputed over $\mathbb Q$. With no resets the unequal cases in the panel reach rank 22. One reset reaches 24, requiring four pairs for a triple repetition of one count, three otherwise. The equal panels reach 23 with one reset and remain there. This is a fixed schedule of entire pair tables. The current attachment model below uses one integer per probe.

**Planner and interpolation.** Take the same seed 23023 and 16 perturbations as XXIII, two price modes and both consecutive edits. For every eligible consumer mask take its first four labels. Repeated visits cannot pay an already paid charge, and a past failure persists. Hence direct replay of all distinct-letter orders and a repeated version of each must agree. Group by failure and consumer masks, keeping the convention that a tied first failure still charges that consumer. The recovered signed differences agree on all 38 cases, including all 24 orders per case.

Write the two nonnegative bills as $A_\sigma,B_\sigma$. The driver checks $2A+3B$ directly on merged charges. For $(1-t)A+tB$ it evaluates all line crossings, endpoints and intervening midpoints. There are 674 distinct interior abscissae counted separately by case. The optimized bill agrees with interpolation of its endpoint values exactly when some order minimizes both, since a positive combination of two nonnegative regrets vanishes only when both vanish. Eight cases fail, all in mode three. A two-charge example from mask 3212 has charges 100 on $(F,C)=(22,8)$ and 495 on $(2072,4)$, one on each endpoint. Each endpoint can reach zero but the interior minimum at $t=20/119$ equals $9900/119$.

**Current challenge.** For the equal-content even and odd appearance histories, sum the ordered bracket over all words in each history. In the triangular [current model](chiral_pilot.py), a nonzero tree must be a comb. A commutator is strictly upper triangular, two such matrices bracket to zero, and further single attachments act on that one-dimensional space by scalars. At the innermost pair, hold its letters fixed and exchange two others. This changes the sign of the appearance order. The remaining scalar product is unchanged because the untouched counts are equal. The argument works for either attachment side and any planar bracketing of these slots. Subsequent fixed attachments or taking linear combinations of the results cannot distinguish the two histories. For multiplicities one and two, direct left-comb replay on all 81 absent, active or owning assignments gives 14 assignments with nonzero individual terms each time. The signed difference always vanishes. The argument concerns histories aggregated before probing. It does not permit independently varying the operation on each hidden word.

## Two missing current labels

[Count recurrences](twentyfour/chiral.py) · [Trees, schedules and mixed bills](../artifacts/campaign24/chiral.json)

Use the strict seven- and eight-label prices inherited from XXII and XXIII. Fix the two endpoint labels as the initial ordered pair, using the largest gap. The other $n=5,6$ labels conceal $k=1,2$ omissions. An initial reading is free. For support $D$ and pair $i,j$ the signed reading is
$$
(w_i-w_j)2^{|D|-2}3^{n+2-|D|}.
$$
Attaching a block $M$ on the right multiplies it by $(2/3)^h$ where $h$ counts newly hit omissions. Reversing the pair changes the sign. Left attachments reverse sign again per attached label. The driver evaluates every distinct replayed ordered support directly as a sum of triangular commutators over all active sets and nonempty owner subsets. It also checks the reversed pair with left attachments on the chosen paths.

In one run before reset only previously untouched labels can add information. A reset returns to the original support. Let $E$ be the family of possible missing sets, $T$ the touched labels and $d,r$ the remaining depth and reset budget. With $k=2$, $E$ is a graph of possible missing pairs. For each fresh choice $\delta=0,1$ with available budget, put $T_0=T$ or $\varnothing$ respectively. Choose $M$ disjoint from $T_0$, split into $E_h=\{S\in E\mid |S\cap M|=h\}$ and recurse on $E_h,T_0\cup M,d-1,r-\delta$. Minimize over moves the worst nonempty child cost plus its edge price. A singleton costs zero. Distinct states at depth zero or inseparable after exhausting all untapped labels with no resets are infeasible.

First minimize depth. Then separately minimize worst total labels and worst mixed cost. The mixed edge cost is $|M|+3\delta+h^2+1+\operatorname{bitlength}(|v|)$ where $v$ is the actual signed reading after this block. It depends only on the number of hits in the active epoch. The previous hit total is constant across the surviving states. An uninformative move can be removed, retaining any needed reset at the following move. The largest possible bit saving per later reading is two and the depth is at most five, so even these savings cannot justify its own reading. For one omission the recurrence recovers the Pascal capacity $\sum_{i=0}^{r+1}\binom di$ by assigning the hit branch one fewer usable reset at the next probe.

For fixed schedules choose all cuts between epochs. A label column is zero or a single one in each epoch. Columns must be distinct, since two identical labels could be swapped in a missing set. Enumerate column subsets up to label permutation. Sums of $k$ columns in base $k+1$ encode all count responses without carries. Their distinctness is equivalent to successful recovery. The asymmetric reading prices are replayed in the actual order.

| Missing two among | Reset allowance | Depth, both | Adaptive labels | Fixed labels | Adaptive mixed | Fixed mixed |
|---|---:|---:|---:|---:|---:|---:|
| 5 | 0 or 1 | 4 | 4 | 4 | 56 | 56 |
| 5 | 2 or more | 3 | 6 | 6 | 54 | 54 |
| 6 | 0 | 5 | 5 | 5 | 79 | 80 |
| 6 | 1 | 4 | 6 | 8 | 68 | 72 |
| 6 | 2 or more | 4 | 6 | 7 | 68 | 72 |

At eight labels a second fixed reset saves one attachment but gives no further saving in the mixed objective. Adaptation can save bits even with equal worst depth and label count. The one-missing control at six candidates drops from five to three probes at one reset, with adaptive and fixed label costs five and seven.


## Four chart losses and two restorations

[Packing driver](twentyfour/packing.py) · [Repair certificates and ranks](../artifacts/campaign24/packing.json) · [Original pricing](twentythree/rdic.py)

At 3,085,553 keep the original six chart bases, 47 indexed addresses, 36 weighted reveal branches and 30 ordered base pairs. Recompute the prices of every pair of erasures against XXIII. If $w$ is the fixed unedited winner, the loss on child $E$ is $v_w(E)-\min_i v_i(E)$. For every one of the $\binom{47}4=178{,}365$ four-erasure panels compare the six possible restoration pairs in lexicographic order. A restricted rival list $R$ substitutes the minimum over $\{w\}\cup R$.

| Pricing | Original winner | One optimal restoration | All optimal restorations | Exact child losses |
|---|---|---|---|---|
| Joint | $(2,4)$ | $(4,16)$ | $(4,16)$ | $(4,16),(16,4)$ |
| Projected | $(4,16)$ | $(2,4),(16,4)$ | $(2,4),(16,4)$ | $(2,4),(16,4)$ |

Each column lists the unique smallest rival set in the stated class. “One” takes the first minimum of the restricted scores and tests membership in the full optimum set. The driver enumerates all smaller lists, retaining counterexample indices to reject unsuccessful ones, then every list at the minimum size. The old projected one-rival comparison loses 63 on the triple $(4,6),(4,8),(16,3)$. On the extended four-address sweep it misses 357 times for total regret 22,491. Using the signed gap without clipping at zero misses seven times for regret 441, and returns the wrong tie set on 130,304 panels. Joint clipping with $(4,16)$ preserves every optimum set even though some nonminimal losses are wrong.

**When must the first restoration be chosen?** Fix three losses. Choose one of them to restore, then let a fourth distinct original address fail. Restore one of the three now missing. Compare against choosing both restorations after seeing the fourth. For each of 16,215 triples intersect the optimal first-action sets over all 44 futures. The archive stores every three-bit intersection and an explicit failing tree. Exactly 261 joint and 224 projected triples have no common first action. Minimum worst regret reaches 4,968 and 2,340 respectively. The disclosed choice can always start with one of the original three, since two distinct addresses are restored.

Independently optimize the rival list for the first decision with exact recourse once the last edit is disclosed. Compute the worst regret of each possible first action under each clipped loss vector. The same minimum rival sets suffice for one minimax first action, every minimax first action, and the full zero-regret intersection as for the disclosed actions in the table. The joint rival $(4,16)$ preserves every one of these choices and misprices 18 minimum worst-regret bills. The projected rival $(2,4)$ alone misses 22 first actions, changes 39 minimax tie sets and misprices one minimum worst-regret bill. For the bills both conventions require both rivals listed under exact child losses. This tests each list of size zero through two, grouping only identical clipped vectors.

**Common rank support.** On the same chart rows test spanning both reductions modulo two and three. For field ranks $r_2,r_3$ let $\nu$ be the greatest size of a simultaneously independent set. A spanning support contains two bases meeting in at most $\nu$ elements. Conversely a maximum common independent set extends to both bases. Thus the exact minimum is $r_2+r_3-\nu$. The search uses row exchanges and certifies the result with a recorded cut $A$ satisfying $r_2(A)+r_3(E\setminus A)=\nu$. This equality is enough to check optimality independently of the search.

Use the original winning bases, competing bases, their union, and all six. Test each intact and after three fixed deletion patterns. All 16 cases attain the larger individual rank as a shared spanning size. On all 47 rows the ranks are 23 and 24. A selected three-adic basis minor has valuation four at two. After the critical erasures $(2,15),(2,16),(10,4)$ both ranks are 21, but the selected three-adic **column minor** still has valuation two at two. Different column pivots on the same row basis matter. A separate two-row check on $[2],[3]$ requires both addresses despite both individual ranks being one. These rank tests concern the physical integer rows. Pricing also uses higher parity information, and preserving rank alone gives no decision guarantee.

## Two protection changes at a common deadline

[Mark search](twentyfour/marks.py) · [Disclosure tables, trees and local ranks](../artifacts/campaign24/marks.json) · [Original recipes and question menus](../artifacts/campaign22/marks.json)

Keep the 91 cases, 2,899 binary minimum recipes and all conditional families from the XXII windows of at most ten labels. The hidden state is the original recipe, observed outside the window. Start with odd-cardinality labels protected, toggle one label and then any label, allowing immediate undo. At each edited mask retain the protected labels actually present in that hidden recipe. A replacement must contain them all. Intersect **all** valid replacement sets when a leaf must give one common feasible answer. Use a single failure symbol when no signing exists.

One decision tree of questions about the original recipe must finish by the deadline for both states. At a node $S$ discard tasks already constant or admitting a common answer, according to the requested service. Each remaining question partitions $S$ by the corresponding original label bit. Minimize one plus the larger child depth. A child can never lose an already common answer. This justifies discarding solved tasks. Every selected question tree for the joint objective is replayed with the unpruned task list. Compare disclosure of both toggles before questions, disclosure of the first only, and disclosure of both after questions. The first two cases take the maximum over disclosed choices after optimizing each tree. Orders are counted separately even if their final masks coincide.

The 1,384 conditional families give 515,903 histories including 26,135 undos. For joint feasibility and price, late disclosure costs more than early on **393** families. Disclosing only the first saves depth on 22 relative to late. Full early disclosure improves on first-only on 391. Overlapping conditional families contribute separately.

| Control | Both early | First only | Both late |
|---|---|---|---|
| 1,118,792 with 68 possibilities | 5, 6, 6, 6 | 7, 6, 8, 8 | 7, 7, 8, 8 |
| 1,196,568 with 696 minima, menu 1, 24 possibilities | 3, 0, 3, 3 | 5, 0, 5, 5 | 6, 0, 6, 6 |

Entries give price alone, feasible replacement alone, both answers, and one cheapest replacement. The 24-state control already has a common feasible answer. The price still requires up to six questions when the changes are hidden.

**Signed control.** Every signing on a fixed binary recipe has the target parity. Hence matching the target modulo three is equivalent to matching it modulo six. At most five summands hit one cell. The only possible six-unit discrepancy is a target one replaced by $-5$ under five hits. Enumerate these discrepancy choices and solve the exact sign cardinalities on each fixed support, replaying all entries. No nonzero discrepancy survives. Exactly 2,875 recipes admit a signing both locally at three and integrally. On each recipe the three unsigned factor matrices have equal ranks at two and three, including on all 24 failures. The first exact signing, when it exists, preserves every tested local Smith profile. Capping at eight is sufficient since the nonzero minors have magnitude at most 16 by the column norm bound. Local ranks cannot decide these signs. Among 1,259,275 hidden-state and edit-mask comparisons counted once per distinct mask in each family, 216 have a binary optimum at 16 but no admissible signed replacement. This experiment permits exact signs on a frozen binary support or replacement by another listed support. It does not enumerate unrestricted ternary factorizations.

## A signed producer for the Plan 29 demand

[Production and lower bounds](twentyfour/stock.py) · [Exact bridge nodes and control](../artifacts/campaign24/stock.json) · [Previous fixed-service obstruction](campaign23_history.md#two-extra-directed-services)

Retain trial `dc56932…`, its selector, 25 literal source terms, protected owner, sealed anchors and peak ceiling 32. Rebuild all 37,030 original services. The selector admits 35,623. Among their 634,481,253 unordered pairs 426,846 meet the relaxed R2 balance condition and none covers a minimal literal deficit. Even a monotone availability closure with the original nodes stops at 25. The 16 previous shell primitives were also tested separately as replacements of the old zero relation. This control keeps its original operation alphabet.

**Added operation.** Permit a signed rank-one zero relation obtained by splitting one factor $v$ as $l+r$ while keeping the other two fixed. Every factor is a signed singleton or signed pair on nine coordinates. The three changing supports are distinct. A split consumes its literal input and produces both output witnesses, preserving the full integer tensor. Every step costs one additional live term. No protected or sealed input may be consumed. Dictionary columns must be distinct at every prefix. These are new relations in an explicitly extended grammar. They carry no inherited service IDs or extra catalogue resources. The original catalogue alone cannot supply them.

Write a factor as a sum of signed coordinate vectors numbered 1 to 9. Start with `e734ab0f…` having factors $(e_5+e_7,e_1+e_4,e_4+e_7)$. Perform the following five splits. The row names are unambiguous digest prefixes in the archive.

| Input | Changed factor | Outputs in order |
|---|---|---|
| `e734ab0f` | $e_4+e_7=(e_4-e_6)+(e_6+e_7)$ on Z | `753320c4`, `44dabcfb` |
| `44dabcfb` | $e_6+e_7=(e_1+e_6)+(-e_1+e_7)$ on Z | `0cfa3999`, `2923496d` |
| `0cfa3999` | $e_1+e_4=(e_1-e_6)+(e_4+e_6)$ on Y | `baebdb0e`, `cf4b5b7d` |
| `baebdb0e` | $e_5+e_7=(e_2+e_5)+(-e_2+e_7)$ on X | `c056b44e`, `dfa7ef87` |
| `cf4b5b7d` | $e_5+e_7=(e_4+e_5)+(-e_4+e_7)$ on X | `476dcea0`, `e47a144b` |

Here `c056b44e` is the designated target relation's input $Y$ and `476dcea0` is R2, denoted $Z$ below. Run the designated relation last. The live counts are **26, 27, 28, 29, 30, 31**. The fused zero relation from the original term to its six leaves and then the original target relation give 30, 31. Both executions pass signed tensor equality, prefix column checks, protected and sealed ownership, unique resource, designated target and net R2 checks. This replaces the old consuming zero relation and omits the mutually inverse fixed services. Producing the formerly missing `48efe04b` alone also works, in four splits. The old zero relation can then run, but immediately applying the target would duplicate column 61,348.

**Minimum in the split grammar with target last.** Use the graph of 162 signed factors with edges $v\to l$ whenever $v-l$ is a legal residual. Path length is priced in changing factors, so distances add across axes. Minimize over all four even sign redistributions of a required tensor. This gives a lower bound before prefix exclusions. Each of the four individual goals, including the fixed forward input $P=$ `274745f3`, costs at least four. Shortest path searches attain four separately. Independent production of $Y,Z$ costs at least eight.

With one source, suppress branches with no requested descendant. At the common fork choose its splitting axis. On each axis separately minimize the path to the parent plus the two paths from children to the oriented goals. The split axis uses $v=l+r$ and the others use $v=l=r$. Add one for the fork. This accounts for every possible split tree, with discarded leaves ignored only for the lower bound. Minimization over the 17 allowed sources gives **five**, attained above. Four path choices for the selected minimizing fork pass the full checks. No uniqueness claim is made.

**Keeping the fixed pair costs exactly 33 live terms in this grammar.** Use both directions of $P\leftrightarrow Y+Q$ exactly once, in any positions relative to the designated target, where $Q=$ `df69b5f6`. At ceiling 32 at most six ordinary splits fit, since the inverse services have net zero size and the target adds one. Each of $P,Y,Z,Q$ has source distance four. The respective distances of $Y,P,Q$ to $Z$ are 3, 4, 3. From either designated output the distances to $Y,P,Q,Z$ are 1, 2, 3, 2. Joint $P,Z$ costs at least six and $Y,Q$ at least five.

For the three-leaf bound, try each singled-out leaf at the upper fork and all three choices of splitting axis independently at each fork. At the lower fork compute the two child distance sum for every possible parent, then minimize over paths to the fork. Reuse this cost as a child function at the upper fork. This calculation is separable along axes after fixing all leaf orientations. For leaves $Y,Z,V$ with singleton choices in that order, the one-source bounds are $(8,7,8)$ for $V=P$ and $(8,7,7)$ for $V=Q$. Separate sources cost at least eight already by two individual paths.

Call the target and two inverse services special. At least four ordinary splits precede the first special operation. Trace the final $Z$ backwards through its ordinary ancestors. If it has a special ancestor, the last such ancestor must be the target, since reaching $Z$ from either service takes at least three further splits. The target needs exactly four ordinary splits before it and two after it, both of the latter on the path from one target output to $Z$.

* If the target comes first, its $Y$ uses all four earlier splits. No surplus $P$ or $Q$ is possible by the pair bounds. A first inverse service requiring $Q$ cannot be supplied in two more splits. The forward service needs $P$, reachable in two steps only as a sibling of $Z$. Siblings of one split can differ on just one axis, whereas these differ on more.
* If a service comes first it must be forward, as the reverse already needs five splits. Producing $P$ uses all four splits and cannot supply another $Y$. The target consumes the single $Y$ from the forward service. The reverse requires a new $Y$. It cannot be the final sibling of $Z$. At the first split from a designated output, releasing $Y$ would leave the negative of the other designated output on its still occupied column.

It remains to consider a $Z$ with only ordinary ancestry. If forward comes first, $P,Z$ already use the six splits. The forward service supplies only one $Y$ and the reverse and target together need two. The triple bound excludes another ordinary $Y$ leaf. If reverse comes first, the three ordinary leaves $Y,Q,Z$ violate the triple bound directly. If target comes first, $Y,Z$ require at least five ordinary splits, leaving at most one outside their ancestry. Neither $P$ nor $Q$ can descend from a target output that quickly. Whichever service comes next requires an ordinary $P$ or $Q$, giving the other impossible triples. This also shows that the five-split minimum without the pair survives earlier target placement, since producing $Z$ after the target from its outputs would cost at least four plus two ordinary splits.

**Attainment at 33.** From the same source, first change the third factor to $e_1+e_7$, retaining $e_4-e_1$ on the other child. Split the middle factor into $e_1-e_6$ and $e_4+e_6$. On the latter branch change the first factor to $e_4+e_5$ and the last to $e_1+e_6$, producing $Z$. On the former branch change the first to $e_2+e_5$ and split the last into $e_1+e_6$ and $e_7-e_6$. This gives $Y$. Split the residual into $e_3-e_6$ and $e_7-e_3$, producing $Q$. Execute reverse, forward and target. The last four live counts are 32, 31, 32, 33. All prior ownership and prefix tests pass with just the stated one-slot relaxation. This is an upper control outside the original ceiling.

## Live slots and signed execution

[EML driver](twentyfour/eml.py) · [Gate counts, occupancy traces, seeds and schedules](../artifacts/campaign24/eml.json) · [Symbolic lowering](eml.py)

The arithmetic source uses exact fractions. The lowered graph counts hash-consed exponential-minus-logarithm gates symbolically. We verify its wiring and live sets without numerically evaluating the very large exponentials. Arithmetic gate counts exclude input loads and changed-address detection. Live slots include active constants and loads. Allocate the result before freeing the last-use operands. Check occupancy by intervals and by replaying the live register set at every gate. The reported counts use graph construction order within a block.

The fresh route retires the previous outputs, overwrites edited inputs and keeps the full current input vector. Carry starts with all old inputs and outputs. A changed input is released at its last use in the difference calculation. Its replacement remains live until return. The batched route loads all replacements before any gate. The streaming route loads each just before first use. Unchanged coordinates are charged throughout even when absent from the update graph. Both routes return the same state, so the cheapest feasible step under a given cap can be chosen independently at each edit.

**Walsh.** Use the three signed XXIII programs and the 17-point trajectory with widths $1,2,4,8,8,4,2,1$ repeated twice. Each fresh graph has two halvings, sixteen output doublings and four negative output orientations. It takes 87 source gates, and 2,104 lowered gates for the chain or 2,101 for fork and pair. The true fresh peaks are 39 and 63, compared with earlier graph-only peaks of 29 and 47. Visiting outputs depth first in either direction, using left-first, right-first or deeper-first predecessor order, raises the source peak to 41 and the lowered peak to between 71 and 75. These six orders offer no occupancy saving. All programs and updates are checked against the full matrix on unit inputs or by direct trajectory replay, with all signs and scales included.

At every width $w=1,\ldots,16$ test all 16 cyclic starts. Batched carry peaks at $33+w$ source slots and $36+w$ lowered slots. Streaming uses 34 and 37. The carry source cost is $17w$. The lowered cost is $209w-10$ if the edited block contains column zero, $209w$ otherwise. Column zero needs no negative output update. These formulas are observations on the compiled panels. Against the original three fresh programs, source first favors reset at width six and lowered arithmetic at width eleven. At width eight this reproduces the earlier reversal. If a cold start must fit the original 63 slots, carry occupancy never binds.

**Lowering the cold peak.** Permit a second fresh strategy. Form Walsh rows directly by summing or subtracting inputs in index order. Partition the 16 outputs into contiguous nonempty blocks. Share gates within each block and keep earlier output registers live. Price all 136 intervals against both caps. A shortest path from 0 to 16 over fitting intervals optimizes all $2^{15}$ partitions, separately for source and lowered costs. Compare with the original three programs. A single block costs 170 source and 1,915 lowered gates, peak 33 and 62. Sixteen singletons cost 240 and 4,080 but peak at 33 and 36. These alternatives affect the gate optimum even with unlimited slots.

| Common cap | Load order | Source / lowered gates on the 17-point stream minimizing lowered gates | Reset positions including start |
|---:|---|---:|---|
| 36 | Either | 4,080 / 69,360 | Every position |
| 37 | Stream | 1,260 / 16,547 | 0 |
| 43 | Batch | 1,671 / 25,107 | 0, 4, 5, 12, 13 |
| 43 | Stream | 1,259 / 16,347 | 0 |
| 44 | Either | 1,259 / 16,284 | 0 |
| 63 | Either | 1,190 / 14,405 | 0 |

At 43 the first infeasible batched carry is exactly width eight. Streaming makes every width feasible at 37. At 63 the lowest source total is 911 gates, with 16,327 lowered gates. The best lowered solution switches to direct blocked initialization. At that cap the lowered gate count first favors reset at width ten against this expanded menu. None of these minima optimizes arbitrary DAG schedules.

**Planner.** Each mode has 229 grouped inputs, fourteen outputs and edits of widths 107 and 52. Rebuilding the charge profiles and detecting edits are outside the priced graph. Both modes give the same physical counts. Fresh source and lowered peaks are 244 and 426. Batched updates peak at 351 and 354, then 296 and 299. Streaming updates give 245 and 248 at either width. The cold lowered peak dominates the shared cap. The three positions together require 2,672 source and 31,515 lowered gates under continuous carry, compared with 4,632 and 51,597 for rebuilding.

**Signed bit planes in both directions.** Use both unrestricted modulo-six matrices above. Set $A=(2,3)$ and $B=(4,3)$ or $(-2,-3)$. For the integral target $S=A\otimes B$ take $B'=B+(8,-1/64)$ and two unit labels with right legs $B'/2\pm(1/4,-1/4)$ and common left leg $A$. At power one and $c=3$ the resulting map $P$ satisfies
$$
S-P=8(-2,0,-3,0)+(0,2/64,0,3/64)
$$
in row order. Both coefficient tables have dyadic height seven in the signed exponent convention. Their expansions stay below the bound of $2(2\cdot7+1)^2=450$ plane products. Recover the exact two maps in reverse by grouping each seed by label, leg and exponent. Merging signed restrictions first loses this provenance, so retain the seed list. Direct and merged graphs are checked on both unit vectors.

| Right leg | Map gates and peak | Raw planes, gates and peak | Merged planes, gates and peak |
|---|---|---|---|
| $(4,3)$ | 12 / 564, 9 / 24 | 36 terms, 67 / 1,389, 20 / 32 | 6 terms, 14 / 486, 10 / 22 |
| $(-2,-3)$ | 12 / 564, 9 / 24 | 20 terms, 40 / 923, 17 / 32 | 6 terms, 15 / 501, 10 / 24 |

Each pair gives source and lowered values. At 24 slots both direct and merged programs fit, both raw plane schedules fail. For a separate truncation check divide $P$ by eight, transfer nonnegative powers to the integer part and retain discounts through $2^{-8}$. The omitted signed tails are $(0,1/256,0,5/512)$ and $(0,-1/256,0,-3/512)$. The exact identity includes these tails and the original low residual divided by eight. The truncation is an additional finite check with its own cutoff, independent of any asymptotic error estimate.

## What are the new deep connections between the recurring lines that the past campaigns revealed?

1. **Precision and common support.** In `jets` the endpoint residue controls both clearing exponents, yet loses normalized coefficients. In `witness` the exact minimum common tangent menu can cost two rows while predicting the changed jet needs at most one on this panel. In `packing` a common row basis can require different column pivots. For XXV test the minimum common menu simultaneously across all intermediate precisions, using the rank-sum cuts as lower certificates when the observations are linear. In reverse feed the actual incompatible digit pairs into chart and `marks` reconstruction, demanding both a shared support and an executable signing. Keep the two-row obstruction and the 24 failed sign supports.
2. **The observation and the decision can have different thresholds.** The `pascal` order space has a one-dimensional missing direction at two positions for equal counts. Ordered `chiral` brackets cannot see it, even with repeated attachments. In XXV insert one operator outside the triangular commutator model and find the least degree or matrix size detecting that alternating history. In reverse use the residue bound to price count probes on unequal contents, comparing entire pair tables against one scalar per response. Keep the 38 signed bills and all eight optimizer defects.
3. **Disclosure and resets.** In `packing` correct rival prices still admit no common first restoration on hundreds of triples. In `marks` even universal feasibility leaves a delayed price burden. Give the first restoration a limited number of questions about the next deletion, and compare the resulting exact decision trees to the protected-label depths. In reverse replace yes/no protection questions with count probes subject to the `chiral` reset budget. Retain every common answer and the undo histories.
4. **Physical ownership and arithmetic sharing.** The `stock` producer needs one shared fork and fails with the two old fixed services retained. In `eml` moving replacement loads saves 8,760 lowered gates on the cap-43 trajectory, while retaining labels can prevent premature bit-plane merging. For XXV add a genuine signed merge on the surplus factors and price its exact last-use time. Test whether a peak-32 execution now retains both services. Keep the 31 and 33 controls including all target positions. Conversely require the direct, merged and streaming programs to retain the literal derivation of each output and every signed plane label until its last authorized use. Check the original 24-slot control, all blocked resets and the four width-eight edits.

## Reproduction

Run at repository root with the archived predecessor inputs. The stock driver also reconstructs the named Plan 21 source and the 37,030 inherited services, and checks the Plan 28 and 29 bindings. Timings are kept out of the mathematical records. The stock timing combines a full reconstruction with the added retained-pair check timed separately during replay on an independently rebuilt service list.

~~~sh
out=$(mktemp -d)
for panel in jets witness pascal chiral packing marks stock eml
do
    python -B -m composition.campaign24 "$panel" --seconds "$out/$panel-seconds.json" > "$out/$panel.json" || exit 1
    cmp "$out/$panel.json" "artifacts/campaign24/$panel.json" || exit 1
done
python -B -m unittest -v test_composition24_history
python -B -m composition.frontier
~~~
