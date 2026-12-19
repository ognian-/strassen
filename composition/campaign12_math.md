# Campaign XII · Which intersections count?

**19 December 2026** · [Main report](campaign12.md) · [ATG, RDIC and clock background](campaign11_rdic_fox.md) · [XI's calculations](campaign11_math.md) · [Checks](../test_composition12.py)

**Any three charts work together. All four fail.** At 2,474,431 the same parity class lifts modulo eight for every three of the observations in bases 2, 10, 12 and 5. There is no common lift even modulo four for the four observations together. The [four lifted vectors and one obstruction](../artifacts/campaign12/union.json) are under `four_way`.

This distinction matters to inclusion–exclusion. Counting the parity classes that pass all the requested tests allows a different lift for each test. Stacking the observation matrices asks for one lift that works for all of them. Sometimes substituting the second count for the first gives the correct total by cancellation. The individual terms can still be wrong.

## F. Route components

Keep [X's based loops](campaign10_digits.md) and the ordered carry charts $(2,4,8,10,12,16)$. For each endpoint $z$ of a square at centre $n$ the two intermediates satisfy $a+b=n+z$. Thus the partner of $a$ is determined. After merging duplicate edges the components are disjoint pairs, with identical path carries on both sides. A one-component endpoint contributes no loop and deleting it never affects these tests. Elsewhere remove **both** intermediates of the chosen component. Rebuild the loops by returning through the least remaining representative at each endpoint, including when that representative has changed.

The [enumeration](twelve/digits.py) regenerates the original loop bases before evaluating 238 singletons and 9,580 pairs. Each [record](../artifacts/campaign12/digits.json) gives the loop count, integral carry rank and nonunit Smith factors. Component indices start at zero. Pairs are in lexicographic order.

| Centre | Original loops / rank | Inert components | Active components | Pairs tested | New outcomes |
|---|---:|---:|---:|---:|---|
| 294,001 | 47 / 26 | 627 | 91 | 4,095 | Only units |
| 1,524,181 | 32 / 18 | 697 | 61 | 1,830 | Four singles give a two. Two pairs give a three |
| 3,085,553 | 46 / 24 | 765 | 86 | 3,655 | Order four can disappear, double, or gain a companion two |

At 3,085,553 count the loss of divisibility by four in the largest Smith factor. Four single deletions leave only units and ten leave a two. The other 72 preserve the four. The **eight additional minimal pairs** are precisely
$$
 \{14,15,70,71\}\times\{76,77\}.
$$
Each leaves 44 loops, rank 23 and only units. Replacing the second set by $\{78,79\}$ yields eight pairs of rank 24 with nonunit factor eight. Eight further pairs have factors $(2,4)$. These minimality statements cover singletons and pairs. Larger minimal sets are possible.

### What changes at the next modulus

Group all 26 exceptional pairs (eight minimal pairs, eight eights, eight $(2,4)$ and two threes) by identical remaining loop lists. For all seven lists [recompute the Smith factors](../artifacts/campaign12/refine.json), ranks modulo 2, 3 and 5, and the liftable parity dimensions through modulus sixteen. The two pairs $(49,53),(49,54)$ at 1,524,181 give ranks $(18,17,18)$, detecting the three independently.

For a concrete comparison at 3,085,553 use the signed discrepancy $\Delta_k(t)$ from [section I](#i-the-geometry-of-inclusionexclusion). Put $P(t)=2^{24}t^2(1-t)^3$.

| Omitted | Nonunits | Dimensions at 2, 4, 8, 16 | $\Delta_3$ | $\Delta_4$ |
|---|---|---|---|---|
| 14, 76 | None | 21, 21, 21, 21 | $P$ | $P$ |
| 14, 78 | 8 | 21, 21, 21, 20 | $P$ | $P(1-t/16)$ |

The common parity dimensions and the entire diagonal discrepancy through level three fail to distinguish these two. The mod-sixteen dual certificate in the second row has functional mask 3. Other deletions can reverse the sign of the discrepancy. For $(6,12)$ the full value at each of levels 2 through 4 is $-2{,}080{,}374{,}784$.

**Marking controls.** Repeat XI's near and far endpoint orders after removing 0, 80 and $(14,76)$, one example per minimal outcome type. In all six runs each of the fourteen marked generators has nonzero carry. Killing the near marks loses rank 10 and leaves 13. Killing the far marks loses rank 14 and leaves 9. Nielsen elimination in each order instead supplies fourteen explicitly checked primitive kernel words. The remaining free kernel ranks are 8 for either singleton and 7 for the pair. The two-letter commutator on unmarked letters retains both ordered quadratic terms. The prime prediction experiment stays closed.

## G. Lifting a common parity class

For an integral map $C$ on the marked loop lattice $\mathbb Z^d$ write
$$
 F_k(C)=\{\bar x\in\mathbb F_2^d:\exists x\equiv\bar x\pmod2,\ Cx\equiv0\pmod{2^k}\}.
$$
For nonzero Smith factors $d_j$ the dimension is $d-\#\{j:v_2(d_j)<k\}$. This follows by reducing to diagonal form. Thus the whole local ATG mass $\sum_j q^{v_2(d_j)}$ and the domain dimension suffice for these individual counts. For a family $S$ let $C_S$ be the vertical stack in the same coordinates. Then
$$
 F_k(C_S)\subseteq\bigcap_{i\in S} F_k(C_i).
$$
At level one equality always holds.

### Appending charts

For each of ten fixed complexes start from each nonempty substack of the six charts. Append one observation from $3,5,6,7,9,11,13,14,15,18,20,25$, keeping the graph and its loops fixed. These integer quotient rows measure the signed path sum of $\lfloor|\delta|/b^j\rfloor$, using the original orientation and $1\le j\le32$. The [algorithm](twelve/union.py) also reconstructs every original nonzero row by this rule.

Store integer pivot rows with their first arrival level. Reduce mod two, subtract the **integer** pivot when its bit is used, divide even residuals by two and repeat. The rows from level $j$, starting at zero, represent pivots with weight $2^j$. At a fixed depth, subtracting an earlier pivot means using an allowed multiple of its weighted row. The operations preserve the generated constraints modulo the target power, and the discarded tail is divisible by that power. The pivot parities are independent, so each successive binary digit can solve the remaining equations. Their cumulative span is therefore the annihilator of $F_k$. Appending rows reuses the initial unit pivots and reinserts each later cached row at its own level. Tests also enumerate all lifts for small three-column matrices.

All 7,560 updates agree with fresh elimination as **subspaces** at all three levels. The [timings](../artifacts/campaign12/rdic-seconds.json) total 1.97 seconds for setup including the single-chart flags and 12.96 for updates, against 35.11 for fresh elimination. Both use the same materialized input rows. The comparison excludes later certificate generation and the seven-chart analysis.

For this measurement the first stack is itself **one** observation. The gap is the dimension lost on requiring a common lift with the appended chart.

| Lost dimensions at 2, 4, 8 | Cases |
|---|---:|
| 0, 0, 0 | 7,114 |
| 0, 1, 1 | 369 |
| 0, 0, 1 | 45 |
| 0, 1, 0 | 24 |
| 0, 2, 2 | 8 |

A gap can close when the separate flags shrink. The [record](../artifacts/campaign12/rdic.json) retains dual rows for each of the 446 nonzero profiles.

### What one marked row predicts

Freeze XI's identity at 3,085,553, with zero-based row indices within the original 32-row charts,
$$
 -3C_{2,16}-C_{2,18}+2C_{2,19}+C_{10,3}+C_{10,4}=4e_{46}^{\mathsf T}.
$$
Delete each nonzero row of the pair in turn or none. Add a third chart from the twelve new bases or none. Predict a level-three gap if all five rows remain and the last coordinate functional is independent of the separate constraints. Any common lift modulo eight must have even final coordinate, proving sufficiency. Of 325 trials this detects **100 of 136** failures, misses 36 and never fires on the 189 compatible cases. This is a sufficient certificate on the indicated marked domain.

### A minimal four-chart failure

At 2,474,431 take bases $(2,10,12,5)$ and parity mask 9,700,576 in the 32-loop basis, least significant bit first. For each omitted base, the vector under `four_way.omitted` has this parity and annihilates every retained row modulo eight. Stack the nonzero rows of the four charts in that order. The archived dual $y$ satisfies $y^\top C=2w^\top$ with parity mask 77,486 for $w$. The binary dot product with 9,700,576 is one. Hence $y^\top Cx\equiv2\pmod4$ for **every** representative of this class. This rules out a four-way lift at both levels and certifies minimality for this class. The tests multiply the four vectors and the dual directly.


## H. Partly shared clocks

Use [XI's clock](campaign11_math.md#detecting-a-shared-clock) at $u=1$ with $\rho=3/16$. In each copy of Walsh 16 choose a submultiset of positive exponents $1^4,2^6,3^4,4^1$. Let all selected occurrences share one random clock. Other occurrences use independent clocks. Compare the expected product of sums with the fully independent product. A pair contributes a gap only when both occurrences are selected. Unit modes have zero gap.

Ordinary deterministic exponentials factor exactly. The mixed responses also agree at $[t^n\log^n t]$. At $t^{n+1/2}\log^n t$ the shared minus independent gap for a selected pair is
$$
 \frac{\pi\sqrt3}{4}(\sqrt a+\sqrt b-\sqrt{a+b})
 \frac{[-\rho(a+b)]^n}{n!}.
$$
Divide out the common scale $(\pi\sqrt3/4)(-\rho)^n/n!$. Split radicals on the rational basis indexed by $1,2,3,5,6,7$. This supplies six integer coordinates per order. The [calculation](twelve/fox.py) checks each column against XI's exact convolution through order six.

Count selected modes by vectors $x,y$. There are $5\cdot7\cdot5\cdot2-1=349$ nonempty profiles per side. Unordered profile pairs with repetition give 61,075 cases. The ten unordered mode types have weights $x_a y_a$ on the diagonal and $x_a y_b+x_b y_a$ off diagonal.

| Half orders included | Rational matrix rank | Distinct observations |
|---|---:|---:|
| $1/2$ | 6 | 60,136 |
| Through $3/2$ | 9 | 60,366 |
| Through $5/2$ | 10 | 60,366 |

The first coefficient detects all nonempty couplings by strict positivity. The first two distinguish all 60,366 weight vectors in this bounded family. At three coefficients the linear system has full column rank even for arbitrary rational weights on the ten types. The [archive](../artifacts/campaign12/fox.json) includes a first-order collision. The two profiles themselves remain ambiguous. Selecting one and four copies of mode 3 produces the same four pairs as selecting two and two. No pairwise response distinguishes these choices.

### Storage-constrained regular jets

Use the eleven signed Gamma products, fixed branch, order six, rational arithmetic and live coefficient convention from [XI](campaign11_math.md#a-finite-compiler-test). Retain the four input jets. Count live coefficients between convolutions including both the parent and the completed result. Stream completed outputs to a common sink. Exclude scratch space and object overhead.

Search two case orders (original and prefix-grouped, recorded as permutations) and every subset of the four repeated nontrivial prefixes, 32 plans. Start each case at its longest retained prefix, compute any missing suffix and evict a saved value after its last actual read. Compare to the direct and retain-everything programs. All products agree coefficient by coefficient with independent log-jet exponentiation.

| Plan | Convolutions | Multiplies | Adds | Peak slots | Median ms |
|---|---:|---:|---:|---:|---:|
| Direct | 38 | 4,456 | 2,943 | 202 | 34.8 |
| Retain everything | 24 | 2,510 | 1,417 | 510 | 19.4 |
| Last use, original order | 24 | 2,510 | 1,417 | 262 | 18.9 |
| Best under 202 | 31 | 3,483 | 2,180 | 202 | 26.3 |
| Best under 256 | 24 | 2,510 | 1,417 | 232 | 18.7 |
| Best under 320 | 24 | 2,510 | 1,417 | 232 | 18.1 |

At the direct storage limit arithmetic falls by 23.5%. At 232 slots all 46.9% of the arithmetic savings return. These optima are restricted to the stated left folds, prefix choices and case orders. [Timing](../artifacts/campaign12/fox-seconds.json) alternates forward and reverse plan order with one warmup and fifteen measured runs per plan. It excludes planning. Repeated occurrences of a factor retain their analytic multiplicity.

## I. The geometry of inclusion–exclusion

### I.1. A polynomial for the error

For nonempty $S$ define $A_S=|\bigcap_{i\in S}F_k(C_i)|$, $B_S=|F_k(C_S)|$ and $d_k(S)=A_S-B_S\ge0$. Use the sign of **substituted inclusion–exclusion minus actual union**, so
$$
 \Delta_k(\mathbf z)=\sum_{S\ne\varnothing}(-1)^{|S|}d_k(S)\prod_{i\in S}z_i.
$$
The opposite error convention negates the polynomial. On a Boolean request this is the signed count error. At general $0\le z_i\le1$ it is the average error for independent retention with those probabilities, by linearity. Write $\Delta_k(t)$ for its diagonal.

For each of ten centres, three levels and 63 nonempty stacks, compute $A_S$ from the span of the **separate** annihilators and $B_S$ by eliminating the stack. Compare each joint dimension with Smith reduction. A subset sum transform gives the unions and signed errors for every request. Superset Möbius inversion of $A_S$ gives the nonnegative counts of exact membership patterns. Reconstruct the union again by summing patterns meeting the request. The [1,890 records](../artifacts/campaign12/union.json) use low-to-high bits in chart order. Slot zero is a zero sentinel in the intersection arrays. For inversion the empty intersection has size $2^d$.

Only 3,085,553 at level three has nonzero terms. The unique minimal support is $\{2,10\}$. In every stack containing those charts, $A_S=2^{27}$ and $B_S=2^{26}$ without 12. Including 12 divides both counts by sixteen. Charts 4, 8 and 16 consist of subsampled base-2 rows and zeros, verified in the marked basis. Adding any of them to an affected stack changes neither count. Thus
$$
 \boxed{\Delta_3(\mathbf z)=
 2^{26}z_2 z_{10}(1-z_4)(1-z_8)(1-z_{16})(1-z_{12}/16).}
$$
All sixteen nonzero terms cancel at the full request. The zero at $t=1$ has multiplicity three. The only Boolean requests with nonzero error are $\{2,10\}$ and $\{2,10,12\}$, giving 67,108,864 and 62,914,560. At $t=1/2$ the mean is 2,031,616.

More generally, if toggling chart $j$ multiplies every deficit on subsets omitting it by a fixed $r$, then pairing the two coefficients factors out $1-rz_j$. Comparing coefficients proves the converse. Pure redundancy on the affected supports gives $r=1$. A second copy of an existing chart can instead be merged by replacing its retention parameter with $z+z'-zz'$, since either copy suffices. A redundant constraint inside an intersection need not be a redundant set in a union.

### The twelve extensions

Recompute with seven **separate** charts, appending one new base at a time as bit 6. This differs from section G's test against a previously stacked first map. For each of 360 centre, level and extra-base combinations calculate all 127 terms. Of 74 nonzero polynomials, 44 have nonzero full error (28 positive, 16 negative), four vanish to order one and 26 to order three. In all 74 the number of extracted unit toggle factors equals the measured vanishing order at one. This is a finite observation. The [factor records](../artifacts/campaign12/rdic.json) retain the unsigned residual deficits keyed by the original masks, including mandatory bits. Factors are indexed by bit position, with value $r$. Reinsert the signs by parity of the mask size.

There are 55 minimal supports of size two, 43 of size three and 14 of size four counted across these experiments. For the four-way example above both $k=2,3$ give
$$
 128z_2z_{10}z_{12}z_5(1-z_4)(1-z_8)(1-z_{16}).
$$
At 3,085,553 level three, adding base 25 multiplies the original polynomial by $1-z_{25}/4$. Adding base 3 introduces new minimal pairs and the full cancellation disappears.

### I.2. How much information suffices?

| Objective | Sufficient data | Limitation |
|---|---|---|
| One chart's lift count | Domain width and local valuation histogram | Individual masses lose relative position |
| Union of a fixed family | Alternating sum of intersection counts, or counts by membership multiplicity | A multiplicity histogram loses labels |
| Every labelled subfamily union | All labelled intersection counts, equivalently exact membership counts with known universe | The union table recovers the intersection table by inversion |
| Actual parity classes | Separate marked subspaces | Counts are invariant under relabelling the ambient space |
| Count common lifts of parity classes | Smith valuations of the joint map and domain width | Separate marked flags can coincide while the stack changes |
| Construct a lift or prove its failure | Marked integer rows or suitable lifted pivots and dual certificates | A dimension alone identifies no individual witness |

In the [matched comparisons](../artifacts/campaign12/union.json), fix the centre, level, family size and inherited order of positions. Of 952 pairs agreeing on singleton sizes, 669 have different union sizes. Of 193 pairs agreeing through pair intersections, three still split. They repeat one comparison at all three levels. All 187 pairs agreeing on every labelled intersection agree on the union, as required.

At 1,282,529 compare $(4,8,10)$ and $(4,8,12)$. Both have singleton exponents $(28,31,32)$ and pair exponents $(25,23,26)$ in lexicographic order, with sizes $2^e$. The triple changes from $2^{20}$ to $2^{21}$. The unions are 6,602,883,072 and 6,603,931,648.

For a separate control take the row $(1,0)$ and append either $(1,4)$ or $(1,8)$. Individually all are primitive and have the same liftable parity subspace at every level. The joint Smith factors are $(1,4)$ and $(1,8)$. At level three the true intersection has size two in each case. The common counts are one and two. Even complete separate marked flags do not determine the joint map.


### I.3. Pricing distinct work

For a fixed program let $W_i$ contain every arithmetic node needed for output $i$. Assign each node a mask of the outputs using it. For request $R$, let $h_j$ count nodes whose masks meet $R$ in $j$ positions. Then
$$
 \left|\bigcup_{i\in R}W_i\right|=\sum_{j>0}h_j
 =\sum_{s\ge1}(-1)^{s+1}\sum_{j\ge s}\binom js h_j.
$$
Every positive multiplicity contributes exactly once by the binomial theorem. For uniform independent retention the expected cost is $\sum_{j>0}h_j[1-(1-t)^j]$, using the full-request histogram. A weighted ledger replaces each unit count by the node's charge.

The [implementation](twelve/reuse.py) compares bitwise union, a running count per node under insertions and deletions, compressed incidence masks, and the full alternating sum. Use all 512 Gray-code requests on nine matrix entries. For longer output lists start empty and toggle every bit in shuffled passes to obtain 512 queries, including full and empty requests. All four exact methods agree on 3,072 queries. [Timing](../artifacts/campaign12/reuse-seconds.json) includes index construction from the same cones, alternates order and takes the median of seven runs after warmup. Bitset union wins on all six small programs.

| Program | Distinct incidence patterns | Sum of single costs | Through pairs | Through triples | Exact full cost |
|---|---:|---:|---:|---:|---:|
| 67-addition matrix program, including products | 23 | 196 | −1 | 133 | 90 |
| Walsh 56 with scale restoration | 30 | 376 | −1,716 | 7,500 | 72 |
| Walsh 57 with different input computations | 31 | 372 | −1,694 | 7,466 | 73 |
| Walsh 57 with different boundary sets | 29 | 376 | −1,715 | 7,501 | 73 |
| Walsh 57 with different live suffixes | 29 | 376 | −1,715 | 7,501 | 73 |
| Execution, all residuals including checks | 35 | 231 | 45 | 374 | 164 |

Negative pair estimates are valid lower bounds and unusable as exact charges. The [archive](../artifacts/campaign12/reuse.json) includes the complete sequence of truncations, dependency masks, error counts and chosen circuits.

**Selection test.** Reverse the output circuits, include the 23 products and both input stages, and give every addition and product unit price. Prune unused nodes of each of the 128 full programs for every nonempty output request. Minimize each price estimate separately, breaking ties by host ID, and then charge actual work. The exact rule chooses 23 different hosts and spends 30,973 nodes in total. The optima apply to these pruned programs. Resynthesizing a request could improve them.

| Selection rule | Costlier choices / 511 | Excess nodes | Worst excess |
|---|---:|---:|---:|
| Singles | 225 | 419 | 5 |
| Through pairs | 350 | 1,035 | 8 |
| Through triples | 43 | 72 | 4 |
| Exact union | 0 | 0 | 0 |

In the Walsh search the requested union is the set of early wires needed by **either** interface. In the execution transfer it is the set of residuals visited up to the first failing check on each input. Include a distinct check node per residual and a fresh memo table per input. The counts agree with all 4,608 held-out replays (2,304 inputs under two orders).

### I.4. What survives a geometric cutoff and clock mixing?

Use the original six observations at 3,085,553. Take $q=e^{-s}$ and sample a depth $K\ge1$ with $\Pr(K\ge k)=q^{k-1}$. Retain each chart independently with probability $q$, independently of depth. The stack Smith factors in [the pilot](../artifacts/campaign11/rdic_fox_pilot.json) have binary valuations at most two. The nested flags thus stabilize by level three, and the first two levels have zero discrepancy. The expected error becomes
$$
 B(q)=q^2\Delta_3(q)=\sum_{i=0}^6 c_i q^{i+2}.
$$
At $q=1/2$ the depth average gives 507,904. At $q=1$ use the stabilized limit. This response is a signed coverage statistic built from the flags.

Set $M_n=\sum_i c_i(i+2)^n$. Ordinary derivatives of $B(e^{-s})$ at zero are $(-1)^n M_n$. With a single shared clock $T$ replace each exponential by $L_1((i+2)s)=\mathbb E e^{-T(i+2)s}$. By XI's leading-log formula the normalized highest logarithm, equivalently the top candidate Laurent coefficient at $-n$ for $n>0$, is $\rho^n M_n$. The first three moments starting at zero vanish. $M_3=-377{,}487{,}360$ gives a coefficient of $-2{,}488{,}320$. All seven signed coefficients are recovered by applying the Lagrange basis at nodes $2,\ldots,8$ to the exact normalized moments through six. This recovers the diagonal polynomial. Labelling information has already been summed out.

**Clock dependence survives earlier.** In units of $\pi\sqrt3/4$ the shared-clock coefficient of $s^{1/2}$ is $-\sum_i c_i\sqrt{i+2}$. Its $\sqrt5$ coordinate is 205,520,896, proving it is nonzero. Give each retention and depth-survival trial its own independent clock instead. The expected response is then $B(L_1(s))$. The triple zero at one pushes its first term to $s^{3/2}$ with coefficient $62{,}914{,}560(\pi\sqrt3/4)^3$. Both constructions have the same highest integer logarithms by convolution. Here a direct deterministic control, an integer-log control and a half-step measurement answer different questions. All [coefficients](../artifacts/campaign12/fox.json) are exact. No numerical pole fitting is assumed.
