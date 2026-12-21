# Campaign XXVIII · What must survive until the next answer?

[Plan](campaign28_plan.md) · [Frozen choices](twentyeight/protocol_history.md) · [Earlier report](campaign27_history.md) · [Independent checks](../test_composition28_history.py)

The deadline changes the result in three different ways. A delayed coefficient costs no extra signed queries in 77 histories, but retaining its predecessor costs up to three extra units. A chart-only commitment excludes 156 restoration histories even with unlimited reads. Two genuine stock mergers now reach peak 31, and a shared partial sum lets 65 Walsh histories change compressed pairs for four fewer additions. On the measurement side a single native Pascal design corrects any erasure in the unbounded content regions proved below. An unmarked cyclic trace first sees the commutator at degree four, still too low to select all required Jones orders.

These are results for the stated finite operations, with all-parameter arguments where specified. The chiral computations use ordered matrix currents and formal series. They do not assume a geometric descent or a theorem on chiral algebras.

## Jets and the first resolving coefficient

[Driver](twentyeight/jets.py) · [Endpoints, thresholds and histograms](../artifacts/campaign28/jets.json) · [Changed-digit formulas](campaign26_history.md#jets-under-repeated-edits-and-dilation) · [Continuation controls](campaign27_history.md#jets-under-one-hidden-continuation)

At $x=(a,b)$ work through degree $j=3^s$, $s\ge1$, with
\[
 F_p(x)=\frac{p^{E_p(x)}}{(6-aX)^j(6-bX)^j},\quad p=2,3,
\]
where the nonnegative exponent is minimal for coefficient integrality at $p$. Denote by $A,B$ the degree 1 through $j$ derivative columns of $6^{3j}/((6-aX)^j(6-bX)^j)$ divided by their joint integer gcd. In each of 1,042 signed histories the two edits $t,t'$ give the same pooled derivative $A t_1+B t_2$ modulo six. There are 79 distinct endpoint and edit cases, all at $j=3$. The 77 histories of strict depth improvement under bit reuse stay separate. Replaying all prior checks also preserves both primes, cancellation, repeated edits, sign changes and the 1,056 exposed binary changes after dilation.

Let $y=x+6t$. An early measurement reads $F_p(y)$. A terminal measurement reads one of $F_p(y+(6,6)),F_p(y+(36,36)),F_p(6y)$ with the continuation hidden. Test either an individual coefficient or degrees $1,\ldots,h$ together. For edits with possible measured endpoints $L,R$ and read coordinates $I$, the exact first separating precision is
\[
 k=1+\max_{l\in L,r\in R}\min_{i\in I} v_p\Big([X^i]\big(F_p(l)-F_p(r)\big)\Big).
\]
Here $v_p(0)=\infty$ and a null entry means no finite precision. Indeed, a collision at precision $k$ needs one cross-pair congruent on every chosen coordinate modulo $p^k$. The driver compares modular arithmetic through $p^{16}$ with exact fractions on every pair. Negating the endpoints only changes the signs of odd coefficients.

**Why the old second coefficient works.** In every case $a,b$ are even and equal modulo four, with the two parity choices of $t$ equal to $(0,0)$ and $(1,1)$ up to interchange. For an even endpoint pair write $U=y_1/2,V=y_2/2$. Here $E_2=2j$ and the coefficient of degree $i$ is $3^{-2j-i}$ times that of $(1-UX)^{-j}(1-VX)^{-j}$. The two parity choices give $1$ and $(1-X)^{-2j}$ in some order modulo two. For odd $j$ the first differing degree is two. Thus one binary read suffices immediately. The old first coefficient needs $k=2,3,4,\infty$ on 547, 180, 49, 266 histories, respectively. With $x=(-2,-2)$ and edits $(1,5),(2,4)$ the endpoints $(4,28),(10,22)$ have equal sums, so degree one never works at either prime.

After any of the three continuations both second-coefficient parities occur for **each** edit. This makes the first read genuinely time-sensitive.

| Prefix | Histories at first separating precision | Among the 77 |
|---|---|---|
| Early binary through 2 | 1 on all 1,042 | 1 on all 77 |
| Terminal binary through 2 | 3 on 575, 4 on 161, 5 on 296, 7 on 10 | 3 on 43, 4 on 18, 5 on 16 |
| Early ternary through 3 | 2 on 64, 3 on 259, 4 on 599, 5 on 120 | 2 on 3, 3 on 20, 4 on 42, 5 on 12 |
| Terminal ternary through 3 | 4 on 807, 5 on 235 | 4 on 51, 5 on 26 |

The third binary coordinate cannot improve any of these two-degree prefixes. Up to the odd units above the first two coefficients are $j(U+V)$ and $\binom{j+1}2(U+V)^2-jUV$. For odd $j$ they determine the elementary symmetric functions at the same precision and hence every higher symmetric coefficient. This argument also explains why the third coordinate can help at three.

## Witness prices before and after disclosure

[Driver](twentyeight/witness.py) · [Observed classes and masks](../artifacts/campaign28/witness.json) · [Previous two-bit witness](campaign27_history.md#witness-for-both-local-digits-and-a-signed-action)

For hidden integer amplitudes $(u,v)$ observe $(Au+Bv)_{1:h}\bmod 6^k$, with $1\le h\le j$ and $k\ge1$. Either amplitudes are independent or $u=v$. Let $\delta\in\{0,1\}$ be an optional common dilation by six. Write $D_\delta$ for the pair of changed digits in degrees 1 through $h$,
\[
 \left(\frac{F_p(6^\delta x+6^{k+\delta}(u,v))-F_p(6^\delta x)}
 {p^{k+\delta-1}}\bmod p\right)_{p=2,3}.
\]
The free late bit $Q$ is the **absolute** terminal binary coefficient at degree two. It equals the dilated reference parity plus the binary changed digit at degree two only if $k+\delta=1$. At higher precision it equals the reference parity.

Compare three requests, always conditional on the public observation.

1. Return $D_\delta$ with no disclosure.
2. Return $D_\delta$ after $Q$.
3. Return $D_0$ before $Q$, then $D_\delta$ after $Q$.

Use binary indices of distinct responses, or ask unit-cost questions about $u\bmod2,v\bmod2,\delta$. The dilation flag in request 3 is available only in the late phase. Compare the best fixed subset in the cell with an adaptive decision tree, measured by worst total questions. Index prices use the ceiling of the binary logarithm of the number of possibilities at each answer, worst over disclosed branches. In request 3 charge the index of $D_0$ and then the largest remaining conditional index given $(D_0,Q)$. In the physical recursion an early common answer permits disclosure immediately. Any further question could still be asked afterwards. Fixed masks are stored as a bit set with bit $m$ indicating success of mask $m$, using weights 1, 2 and 4 for the raw questions.

**A consequence of the digit laws, derived after the trials.** On each public cell of the full integer model adaptive questioning costs exactly as much as the best fixed physical subset for all three requests. Two index bits always suffice including both stages. This statement concerns the raw questions in this paragraph. It does not impose the same bound on candidate-specific signed actions.

* The allowed parity pairs form an affine subspace of $\mathbb F_2^2$, by projection of a coset of the kernel of the pooled map. The same holds after restricting to equal amplitudes. By the [primitive-row argument](campaign26_history.md#witness-for-the-nonlinear-edit-at-every-prefix) the ternary part is fixed at $\delta=0$, and zero at $\delta=1$.
* Unless both endpoints are even, $D_0$ is fixed. The undilated binary response is zero for mixed endpoints. For both odd it can depend only on $u+v$ at the top degree, where the pooled row already determines that parity whenever needed. The undilated degree-two parity is fixed too. Thus $Q$ either identifies the flag or is constant. After dilation the binary response reveals the sum parity in degree one, and the two parities separately for mixed endpoints if $h\ge2$. On an affine line a varying response needs one raw parity, on the full plane it needs both, since flipping either changes the sum. Call that price $r$, with $r=0$ for a constant. If the flag remains hidden and some $D_1$ differs from $D_0$, take such an input with flag one. That leaf requires the flag and all $r$ questions. These questions suffice everywhere. When the flag is given, or the two answers always agree, the equality of costs follows directly.
* With two even endpoints the pooled first row fixes the sum parity. At most one binary choice remains and either varying parity names it. $D_1$ and its reference bit are fixed. If the undilated $Q$ is constant the previous argument applies with the varying branch interchanged. In the staged problem any varying $D_0$ forces its parity question before disclosure. If instead the undilated $Q$ distinguishes the choices, only the bit shared with dilation can leave a late ambiguity. There is then one possible undilated reply in that branch and the flag resolves exactly the cases where it differs from $D_1$. This gives the same fixed and adaptive bill even with an early answer.
* When $D_0$ varies, the first answer thus has two classes and within each there are at most two final replies. Otherwise the earlier four-reply bound applies. In particular with mixed parity and $h<j$ a full dilated image already includes the undilated zero. At $h=j$ primitivity gives an odd derivative entry, excluding a full plane of parity choices there. This rules out a fifth response. The tests include this fifth symbol as an artificial negative control in a 656-case abstract comparison.

The finite checks use the 64 signed endpoint pairs, $j=3,9,27$, $k=1,2,4$, all prefixes and all amplitudes from zero to five. They directly solve these restricted cells, since restricting the representatives need not preserve a general coset. In all **60,816 independent and 18,336 repeated cells** adaptive and fixed prices agree. For request 3 the independent counts by (index, physical) price are $(0,0)$ 34,069, $(1,1)$ 21,164, $(1,2)$ 2,009, $(1,3)$ 154, $(2,2)$ 978 and $(2,3)$ 2,442. With repeated amplitudes these counts are 12,380, 3,598, 2,184, 0, 174 and 0.

For $(-2,-1),j=3,k=h=1$ at pooled zero, $Q=0$ and the only varying bit is $\delta(u+v)\bmod2$. One index bit suffices. On any nonzero reply all three physical inputs are essential. For $(0,1),j=9,k=1,h=2$ even the disclosed flag leaves four dilated answers, so **two** index bits are necessary. At $(-2,-2),j=3,k=1,h=2$ and pooled zero, a staged index costs two where a late-only answer costs one.

**Signed instances.** Return a common minimizing signed action and price for each possible candidate together with the terminal response, using the three continuations from the jet experiment. Check the first deadline before disclosing the bit. In 75 histories some candidate forces the initial digit choice already there, while two can wait. At the second deadline or earlier every history has a conflict, so the final word must distinguish that choice. Without disclosure also send the final toggle bit. Physical questions are the old second-coefficient parity, the dilation flag and the flag for adding $(6,6)$. All 77 need three raw bits without disclosure. With the delayed bit, 31 need one and 46 need two. The latter prices agree with the corresponding indices. These responses serve all possible candidates. The next experiment also prices learning enough about the candidate to execute the chosen actions.


## Marks with paid retention

[Driver](twentyeight/marks.py) · [Count search](twentyeight/marks.cpp) · [Prices, signed actions and trees](../artifacts/campaign28/marks.json) · [Immediate-disclosure control](campaign27_history.md#marks-through-one-more-endpoint-edit)

Use the same 77 signed histories. In each, a hidden candidate and one of the two old digit choices determine the first two replacement requests. The last request also toggles the label indexed by the terminal coefficient bit. Each answer must give a common price and a common minimizing signed recipe, allowing the recorded shared infeasibility. The bit now arrives **after commitment to the first replacement**. It is free. Before then both bit continuations are possible for every initial state, as verified above.

A question gives the number of present labels in any nonempty selected set. It costs its size, including a unit for each attachment of the old coefficient. Allow at most two resets of the used label set, required before reusing a label. In the holding variant add one per question from launch through the irrevocable release of the old coefficient. Release can be decided just before a question. If one child might still use the coefficient then this question must pay for it too. No release fee is due after the last question. The fee is the maximum **total along a path**.

**Optimum.** For both fee rules delaying disclosure has zero surcharge at every depth on this sample. The initial minimum depths 2, 3 and 4 occur 12, 61 and 4 times. The depths first attaining the unrestricted fee are 3, 4 and 5 on 24, 47 and 6 histories respectively, the same in all four variants.

| Unrestricted attachments | With holding | Histories |
|---:|---:|---:|
| 3 | 4 | 2 |
| 4 | 5 | 47 |
| 4 | 6 | 2 |
| 5 | 6 | 26 |

The exceptions paying two extra units at unrestricted depth are histories 12 and 13. At depth three, history 105 pays 15 for a 12-attachment optimum. Histories 92, 93 and 106 have attachment fees **14, 6, 5** at depths three to five. Their held fees are **16, 7, 6**. Thus a disclosure can be postponed without changing the attainable bills even though the previous coefficient matters.

**Certificate.** For each of the 58 distinct games compute maximal subsets with a common first answer and, for each bit value, subsets with all three answers in common. Intersect the latter two families for a check before disclosure. Precompute every count partition. Recurse on the current subset, disclosure state, held or released status, touched labels, remaining depth and remaining resets. As soon as a first answer is common, commit and take the worse of the two bit branches. Any later strategy could reproduce its earlier questions after disclosure at the same or lower cost. Rechecking existence of some common first answer in each smaller branch is redundant because the earlier chosen answer works on the whole parent. The replay uses the actual first commitment.

For a paid question add its current fee to the worst recursive child. Also compare dropping the coefficient for free. Remove constant labels from a question without changing its partition. Any reset that this avoids can wait until the first repeated attachment. Greedily taking the longest legal epoch on a path minimizes resets by induction on the suffix. When the remaining depth is one, reject masks leaving an incompatible pair together and check full intersections on every surviving child. This also handles larger incompatible sets.

For an attachment-only lower bound $L$ remove the depth limit. Replace each count of $r$ labels by at most $r$ singletons and remember previous replies. The optimal singleton recursion is therefore exact and needs no repeats. The analogous lower bound with holding is $\min(L+1,L_{\rm without})$, where the latter forbids the old coefficient. The search stops when the lower bound is attained or the fee is at most the allowed depth, since a cheaper strategy could never ask more questions than its total fee. A complete singleton strategy using the old coefficient first costs at most the number of labels plus one, bounding the search. The depth solver examined 54,492,199 question masks. Independent replay checks every path, reset, charge and signed answer. The inherited 2,201 distinct conflict occurrences and 24 impossible supports are regenerated. A separate two-question enumeration verifies the delayed held fee 10 on history 114.

## Packing with an early chart and late row predicates

[Driver](twentyeight/packing.py) · [Decision recursion](twentyeight/packing.cpp) · [Prices, rejections and traces](../artifacts/campaign28/packing.json) · [Unrestricted comparison](campaign27_history.md#packing-with-one-erasure-or-one-wrong-answer)

For a triple of lost addresses among 47, there are 44 possible new losses. The three choices of first restoration each allow three second restorations, including restoring the new loss. A pair qualifies if its price on the two remaining losses is within $\epsilon$ of the minimum. The price tables and all 113 unchanged forty-row supports are inherited. Before the first commitment ask only equality to one of the six charts. Afterwards ask only the five binary digits of the row index. Repetitions use fresh labels. A query on a subset $X$ of still-possible losses costs
\[
 1+|X|+3\,\#\{\text{charts represented in }X\}.
\]
Choose either polarity and trim to the current possibilities. A single erasure or one false bit can occur anywhere in the entire strategy. Compare asking for just one eligible first action, for a first action followed by a compatible second action, or for all qualifying first choices and, if requested, all qualifying pairs.

**Exact feasibility criterion.** Within each chart intersect the sets of acceptable first responses. Every such intersection must be nonempty. No early conversation can distinguish two losses of the same chart, even with honest answers. Conversely determine the chart by repeated equality checks, correcting an error by majority if required, and choose a common first reply. The row predicates then identify every remaining loss within that chart, so any required second reply can be selected. For all ties, equality of the whole qualifying set is the required common reply. This criterion explains why all-ties recovery fails on **every** one of the two earlier samples at both tolerances. It also proves infeasibility independently of any search bound.

For example, with joint prices, triple $(0,2,4)$ in zero-based archive order and zero tolerance, the losses $(4,0),(4,1),(4,2)$ have first masks 6, 5 and 3. Every pair admits an action and the triple has no common action. Of the 1,890 nontrivial joint two-action histories, **156** fail. The recorded first failing charts have 57 two-address and 99 three-address witnesses. These are shortest inside the indicated chart. More than one chart may fail.

| Price law | Tolerance | Feasible for one / sample | First only, honest / erased / wrong | With recourse, honest / erased / wrong |
|---|---:|---:|---:|---:|
| Joint | 0 | 105 / 261 | 1,365 / 2,595 / 3,930 | 5,064 / 6,905 / 10,414 |
| Joint | 63 | 111 / 261 | 1,365 / 2,595 / 3,930 | 5,356 / 7,320 / 11,030 |
| Projected | 0 | 150 / 224 | 1,875 / 3,750 / 5,625 | 7,124 / 10,337 / 14,968 |
| Projected | 63 | 211 / 224 | 114 / 228 / 342 | 5,405 / 7,900 / 11,483 |

Entries are sums of exact worst fees on feasible histories, including zero-fee cases. On the extended joint sample compare **the same 1,734 feasible histories** with adaptive unrestricted access.

| Fault | Unrestricted | Early charts then rows | Maximum with timing | Same optimum |
|---|---:|---:|---:|---:|
| Honest | 66,653 | 68,567 | 57 | 1,087 |
| One erasure | 89,667 | 96,779 | 78 | 874 |
| One wrong answer | 137,629 | 143,621 | 119 | 878 |

**Price proof.** In an early state compare all chart splits with a switch to each common first response. For a late state with committed first action $p$, stop on a common pair extending $p$. Prune exactly when a fixed row index still contains incompatible required late answers. Every subsequent row reply would coincide there. Else the row bits can identify the row and this test suffices. For the all-ties target compare equality of the whole menu instead. The honest recursion adds the cheaper polarity fee to the larger child fee. The one-erasure version also compares the honest continuation on the unchanged set, since the current question might be erased.

For a possible lie retain $S$ of possible and $C\subseteq S$ of clean addresses. A reply consistent with $A\subset S$ gives
\[
 (S',C')=(C\cup A,C\cap A).
\]
An address outside $A$ can survive only by spending its one lie. Switches preserve the entire state. Genuine splits decrease $|S|+|C|$, and a constant question can be omitted because an honest answer would leave the state unchanged. Once $C$ empties use the honest optimum. Pruning uses only honest lower bounds and attained fees. The Python verifier expands each of 2,273 distinct feasible games from the hex traces, checking fees and all children. Digits 1–6 ask a chart, 7–b a row bit, c–e commit to one of three actions, f commits a first-only or all-ties answer and 0 ends a branch. For $(0,14,22)$ the recourse fees are 40, 52 and 85. The tests independently reoptimize the honest value. All 4,185 previous games are also replayed, retaining 195 triple conflicts and 150,875 adaptive versus 776,051 fixed under one wrong answer across the unrestricted 1,890.


## Pascal erasure beyond equal contents

[Driver](twentyeight/pascal.py) · [Exact and modular elimination](twentyeight/pascal.cpp) · [Sign certificates and exchanged paths](../artifacts/campaign28/pascal.json) · [The 24-reading basis and native path](campaign27_history.md#pascal-recovery-on-every-equality-stratum)

Let $s_0\le s_1\le s_2\le s_3$ be known positive letter counts, $m=s_0$, $g_i=s_i-s_{i-1}$ for $1\le i\le3$ and $G=g_1+g_2+g_3$. Use the assignment $(s_0,s_3,s_1,s_2)$ to the four labels, including ties. Recover an arbitrary rational bill on the 24 orders of first appearance.

**Erasure theorem.** The same 25 native readings at **56 attachments** suffice after any one erased reading in each of these regions.

* $m\ge20+32G$, without a spread limit.
* $G\le24$, without a minimum-count limit beyond positivity.
* At most two distinct counts and $G\le256$, again for every positive minimum.

The finite sweep also covers every $s_3\le49$. For any fixed gap triple at most 1,200 positive minima can fail, all below the first region. No integer zero was found. The theorem leaves the general case open. The [coded sum](campaign27_history.md#pascal-recovery-on-every-equality-stratum) on the other 24-reading basis remains valid everywhere at 102 attachments. We reran that proof including the 267,987 negative and 2,738 vanishing coefficients, its signed bill checks, the 25 equal-content erasure certificates and all 330 earlier sorted content tests.

**Native rows.** On the lexicographic zero-based indices of the class permutations use the path

~~~text
17 16 22 23 18 19 13 12 2 4 10 7 1 15 21 0 5 3 9 11 6 8 14 20
~~~

For each adjacent pair read the cell specifying their two matching positions and letters among the first four slots. For the other two readings assign the letters to $(J,U,R,L)$ and $(J,R,U,L)$ respectively, where
\[
 J=\operatorname{diag}(1,1,0),\quad L=E_{22},\quad R=L+E_{12},
 \quad D=E_{11}+E_{23},\quad U=J+D.
\]
Insert $D$ after the second slot and take entry $(1,3)$ of the left-nested commutator of the resulting five matrices. Each scalar is summed over actual words of each class and applied to the bill.

**Polynomial proof.** In class $\sigma$ let $n_i$ be the counts in its order, $S_i=\sum_{r\ge i}n_r$, $N=S_0$, $C_\sigma$ the number of words. A nonzero prefix contribution uses at least two distinct letters, since specified pairs are unequal and the first bracket kills repeats. For a prefix using $t$ letters with counts $b_i$, sampling without replacement contributes $\prod_{i<t} n_i^{\underline{b_i}}/N^{\underline4}$. Conditioning on the full order multiplies this by $\prod_{i<t}S_i/n_i$, cancelling the first-discovery probabilities already fixed by the prefix. Remove the positive factor $C_\sigma S_1/[(N-1)(N-2)(N-3)]$ from that column. The remaining prefix weight
\[
 \prod_{i=2}^{t-1}S_i \prod_{i<t}(n_i-1)^{\underline{b_i-1}}
\]
has degree at most two, and vanishes on impossible repetitions. Each of the 25 reduced deletion determinants has total degree at most 48 in $(m-1,g_1,g_2,g_3)$. On the lattice simplex of total degree through 48 this gives 270,725 sample points. Take successive differences along each axis to recover the exact expansion in the product binomial basis.

The unshifted sweep gives **6,768,125 nonzero determinants**. Every minor takes both signs even on each of the three two-level faces of the sampled simplex. Thus a single-sign certificate in these coordinates fails. In particular crossing a zero between integer lattice points would not decide the integer question.

**Follow-up chosen after the mixed signs.** A dyadic slope search on the two-level faces suggested the substitution
\[
 m=20+t+32(g_1+g_2+g_3).
\]
We then repeated the complete four-variable computation in $t,g_1,g_2,g_3$. In each minor **all 270,725 coefficients have one strict sign**. Across the 25 minors there are 3,248,700 negative and 3,519,425 positive coefficients. The basis functions are nonnegative on integer points in the orthant and the constant is nonzero. This proves the first assertion. In particular the coefficient of $\binom{t}{48}$ is nonzero for every minor and independent of the gaps by total degree. Each fixed gap triple therefore admits at most $25\cdot48$ bad minima.

For the other two regions, check every remaining $1\le m<20+32G$, using the previous equal-content theorem at zero spread. Group by the number of positive gaps.

| Positive gaps | Maximum spread | Points | Exact fallbacks | Integer zeros |
|---:|---:|---:|---:|---:|
| 1 | 256 | 3,172,608 | 1,187 | 0 |
| 2 | 24 | 457,332 | 164 | 0 |
| 3 | 24 | 1,252,856 | 438 | 0 |

For $d$ positive gaps the count at spread $G$ is $\binom3d\binom{G-1}{d-1}(19+32G)$. Transpose the matrix and eliminate the first 24 columns modulo 65,537. With a nonsingular starting minor, normalize the last kernel entry to $-1$. All other entries being nonzero proves that each replacement minor is nonzero over the integers. Every inconclusive case goes to exact arithmetic. The modular updates use signed 64-bit intermediates, with reduced products bounded by $65536^2$ per subtraction and at most 24 updates per entry. The largest absolute coefficient of an entry in the unshifted binomial basis is 64.

For exact evaluation, fraction-free elimination with row and column swaps computes a full cofactor vector in one pass. If rank drops below 24 all cofactors vanish. Otherwise back-substitute the last pivot as the kernel scale, undo the swaps with the permutation sign and restore the alternating cofactor signs. In both parametrizations exact determinants at $(52,59,61,73)$ and $(87,0,45,91)$ agree with extrapolation and the separate Python calculation. The archive stores counts and exact sums by section and minor. The driver regenerates the coefficients.

**Two-way tree test.** At unit content multiply columns by permutation signs. The pair rows become oriented edges. Write $a,b$ for the two current rows before multiplication and $u=-4,v=4$ for their alternating totals. A spanning tree handles deletion of either current. Removing a tree edge instead leaves a component $K$ on which the signed sum
\[
 \sum_{\sigma\in K}\operatorname{sgn}(\sigma)(u b_\sigma-v a_\sigma)
\]
must be nonzero. This follows by reducing modulo the zero-sum subspaces spanned on the two components. It is also sufficient.

Transfer this argument to the [odd Catalan middle component](twentyseven/odd.py), joining indices whose loop count is one. Use the breadth-first tree rooted at zero with sorted neighbours, unsigned edge incidence, the root coordinate and the all-ones reading. Alternating signs by tree depth orient the tree. The signed total is necessary for loss of the root reading. A proper descendant cut must have nonzero parity imbalance for loss of its parent edge. For three, five and seven pairs the graphs have 3, 20 and 175 vertices and 3, 80 and 3,647 edges. The signed totals are $-1,8,135$. Empty imbalances occur at no cut, vertex 18 and vertex 173 respectively. If the edges can instead be oriented directly, every such cut has positive size. A triangle in each graph prevents a single assignment of signs orienting every unsigned edge.

In reverse, the fundamental cycles here have lengths 3, 4 and 5, with only 4 possible in the bipartite Pascal graph. Test all 463 single edge exchanges of the path by the signed cut rule. Exactly 37 retain unit-content erasure recovery. Among the 21 four-cycle exchanges, seven succeed. For the first passing and failing four-cycle choices check all 330 earlier contents. Replacing edge 0 by position pair $(2,3)$ at encoded cell 4 passes 330. Replacing edge 3 by pair $(0,3)$ at cell 13 passes 322 and fails deletion 4 at unit content. The code $4a+b$ names the two letters. The comparison tests how the cut criterion transports to one other graph and back. The two graph models have different allowed row signs.


## Chiral rotations at degree four

[Driver and reader API](twentyeight/chiral.py) · [All braid tests and 2,436 record probes](../artifacts/campaign28/chiral.json) · [Earlier lift conventions](campaign27_history.md#chiral-averages-and-order-selection) · [Order and label controls](../artifacts/campaign27/fibres.json)

Use the pure-square letters $x=a^2,y=b^2$ in the three-strand braid quotient by the centre, with $X,Y$ their inverses. For lifts $1,a,b,ab,ba,aba$ the image pairs are
\[
 (x,y),\ (x,YX),\ (XY,y),\ (y,YX),\ (XY,x),\ (y,x).
\]
Use the Magnus product $x_i\mapsto 1+T_i$ with inverse series through degree four. Sum coefficients on each rotation orbit of noncommuting monomials. The trace kills additive commutators since $uv,vu$ have the same cyclic image, so it preserves conjugacy. Changing the pure basing of an unmarked lift is an inner conjugation. Thus the sum over lifts is independent of these choices on unmarked pure words. An extra marker at a fixed source position requires a separate check.

**First surviving term.** The trace of $xyXY-1$ vanishes through degree three. Its degree-four coefficients on the orbits of $T_x^2T_y^2$ and $(T_xT_y)^2$ are $-1,1$. Summing the lifts gives $-6,6$. To see this directly, write the commutator difference as
\[
 (T_xT_y-T_yT_x)(1+T_x)^{-1}(1+T_y)^{-1}.
\]
The only quadratic term of the right pair surviving the cyclic cancellation is $T_xT_y$. This degree-four trace equals half the trace of the square of the additive bracket. Lower terms vanished as cyclic expressions, hence remain zero upon substitution. Every lift has linear part of determinant $\pm1$, whose square preserves the result.

The unmarked trace still agrees on all eight earlier conjugation, reduction and cyclic comparisons. Inserting a third free generator at a fixed position changes this conclusion. At the start of $xyXY$ and its $a$-conjugate the summed trace at $T_x^2T_yT_{\rm mark}$ is $-1$ versus $1$, with the first failure at degree four at every shared position. At position four the single-lift trace also separates the unreduced $a$-image and its reduction because the marker is placed before different suffixes. The free Artin alphabet still violates $aba=bab$ at degree one. Both signs of stabilization on all six control words differ in the extra variable at degree one. The underlying cofactor comparisons are replayed separately. These failures limit any claim of descent.

**Twelve Jones cases.** Encode the eight low mask bits in increasing position order by two distinct letters from $x,y,X,Y$. For each of the twelve ordered encodings, take one trace coordinate, summed over records, with or without the sum over lifts. For marked readings insert the third generator at one of eight cyclic positions and keep only terms involving it. Charge every substituted letter. Per record the plain and marked prices are 8 and 9, or 64 and 70 across the six lifts. Excluding constant arrays on the 256 masks leaves 136, 992, 156 and 1,152 choices respectively.

Retain the three earlier minimum count profiles, both insertion states and both phases. Each coefficient of degree $d$ is a sum of contributions using at most $d$ of the eight input bits. Even a variable-length image of a single letter contributes terms depending on that one bit only. For $d<8$ every term cancels between the two parity classes by flipping an omitted bit. Thus **the entire probe menu together** misses the necessary order distinctions $(2,3),(6,7),(10,11)$ in zero-based scenario order. Adding more of the same low-degree scalars cannot correct the failure.

| Task | Minimum Magnus fee | With earlier ordered currents available |
|---|---:|---:|
| Identify insertion | 8 | 8 |
| Identify the count profile | 9 | 8 |
| Recover phase and insertion | Impossible | 9 |
| Allow a common optimal order | Impossible | 9 |
| Identify all twelve cases | Impossible | 9 |

The table optimizes a fixed list by taking unions of separated scenario pairs. Collapse identical pair sets to their least fee, and for each keep the better of omitting it or adding its fee and adjoining its covered pairs. The decision labels use the saved optimal prefixes. We replay the earlier probe comparisons, including 108 successful combined encodings and all cyclic count collisions. Plain unmarked readings cannot tell the three counts apart since moving a singleton does not change its rotation orbit. Probe 39 encodes bits by $x,y$, marks the start and reads the orbit of $T_xT_yT_{\rm mark}$. Its three profiles give 1,894, 1,891 and 1,884 before insertion and add five after insertion.

**Window transfer.** The earlier physical phase windows have 48 records each. In them 2,428 of the 2,436 scalars separate the stages. Probe zero simply counts occurrences of $x$ and yields 192 versus 196, at a fee of $48\cdot8=384$ per window. Probe 39 gives 114 versus 133, costing 432. A stage difference does not identify a hidden sign. The [phase experiment](twentyeight/phase.py) can use `readers()`, which returns the tag, per-record cost and all 256 integer responses. The window results and the parity failure explain why a useful scalar in one ordering experiment may be unusable for the other.

### Follow-up after the degree-four failure

These two readings are separate from the frozen menu. They give a sharp degree threshold in the stated observation model. For the two substituted series $A,B$, summing the products with even masks positive and odd masks negative gives exactly $(A-B)^8$, by expansion in the specified order. Both series have constant one. Thus degree eight is necessary for a phase distinction. In a cyclic trace with a marker inserted after a fixed number of positions the difference rotates to $(1+T_{\rm mark})(A-B)^8$. A term actually involving the marker needs degree nine. A finite sum over lifts cannot lower these bounds.

* **Degree eight, unmarked.** Encode zero by $x$ and one by $y$. Read the cyclic orbit of $T_y T_x^7$. At this degree each position contributes its letter once, so the scalar counts precisely singleton masks. The three profiles all yield 296, 304, 297, 305 in pre-even, pre-odd, post-even and post-odd order. This already permits a common decision for eight attachments. Each physical window has four singleton masks, so the same reading fails there.
* **Degree nine, marked.** Encode zero by $x^{-1}$ and one by $y$. Place a marker at the start and read the orbit of $T_{\rm mark}T_y T_x^7$. The marker fixes the rotation and only a $y$ at a chosen one bit can supply $T_y$. If $z_p$ zero bits follow that one, the coefficient contributed is $-\binom{z_p+6}{7}$ from $(1+T_x)^{-z_p}$. Sum over one bits. The two parity totals are $-20,040,-20,041$. A singleton at positions $0,3,5,7$ contributes $-1,716,-120,-8,0$ respectively. For profile $r=0,1,2$, insertion $e$ and parity $s$, the reading is $-201910-c_r-8e-s$ with $c=(0,1596,3312)$. These **twelve distinct values** cost nine attachments per record. The two physical windows give $-5,730,-6,151$.

Unmarked traces of any degree still miss the three profiles because of singleton rotations. A single scalar that identifies all twelve therefore needs a marked parity term at degree at least nine among the individual orbit coefficients. Direct truncated products check both formulas on every mask. An independent check on the [phase windows](twentyeight/phase.py) keeps the 22 surviving masks after test zero. The degree-nine reading gives $-1048,-1084$ at fee 198. Charging attachments alone makes no claim that evaluating the longer series is free in a gate model. Both witnesses have short direct counters if implemented separately.

## Stock with two consumed mergers

[Driver](twentyeight/stock.py) · [Literal operations, occurrence lineage and checks](../artifacts/campaign28/stock.json) · [One-merge lower bound](campaign27_history.md#stock-including-consumed-merges)

On trial `dc56932e` keep the 25 starting occurrences, 17 available sources, seals, designation and selector. Retain the three services $P\to Y+Q$, $Y+Q\to P$, $Y\to A+G$. Hold $G$ from its designated producer through the end and require the R2 witness $Z$ as well. Only the two inverse services may repeat an equation up to rearrangement and overall sign. All additional operations are signed one-axis splits or, now, up to two signed one-axis merges. The previous classification and all four peak-32 schedules rerun, including the cap-31 exclusion with only one additional merge.

**Peak 31 is attainable with both additional merged results consumed.** The following word gives the column labels of the witness. The exact signed factors, full term entries, producer links and guards are under `result.examples["two/2"]`. Repeated column labels refer to new occurrences after the earlier ones have been used.

| Step | Consume | Produce | Live after |
|---:|---|---|---:|
| 0 | 73427, 73742 | 73337 | 24 |
| 1 | 73337 | 73517, 73832 | 25 |
| 2 | 73517 | 39092, 43142 | 26 |
| 3 | 39092 | 39084, 39087 | 27 |
| 4 | 39087 | 39070, 39074 | 28 |
| 5 | 39070 | 39073, 39086 | 29 |
| 6 | 39073, 39086 | 39070 | 28 |
| 7 | 39070, 39084 | 39071 | 27 |
| 8 | 39071 | 39073, 39091 | 28 |
| 9 | 39073 | 37048, 61348 | 29 |
| 10 | 37048 | 36958, 37858 | 30 |
| 11 | 37858 | 39883, 62158 | 31 |

The additional merges at 0 and 7 supply the very next operations. In particular the target uses the fresh 39073 from step 8 after the inverse at step 6 consumed the earlier occurrence. Verification reconstructs every bridge node, checks the selector and both required returns, enforces seals and unique simultaneous occupied columns, and compares the full signed tensor sum at every live prefix. The test independently checks every signed equation and every parent link.

**Search coverage.** Start with 2,808 distinct seven-split sets from the six previous ancestor families. Besides the required inverse pair, 242, 1,904, 584 and 78 sets have zero through three duplicate equations respectively. Two local changes can remove at most two such repetitions. First add two literal merges to equation-clean sets, allowing the second to use the first output. Then try two changes of split parent. In a split $u\to v+r$, retain a daughter $v$, take an available literal $h$, merge $u+h\to w$ and replace the split by $w\to v+r'$ with $r'=w-v$. Test both one-axis operations exactly. A later change may use the first changed split again. At the intermediate step keep at most one duplicate beyond the inverse pair and at most two missing occurrences. This defines the explored neighbourhood.

For a proposed operation set, total the starting and produced occurrences by signed literal. Subtract every required occurrence and reserve $G,Z$. Any deficit excludes all orderings. Otherwise search all interleavings by the subset executed, live signed literals and flags for actual consumption of the two merge results. An input must be live and unsealed. After consumption the outgoing columns must be distinct and free, and the cap must hold. Store counts and one path for each terminal flag set.

| Search | Generated | Pass equation test | Pass inventory | Distinct after inventory | Legal schedules |
|---|---:|---:|---:|---:|---:|
| Two literal merges | 13,492 | 4,564 | 316 | 192 | 716 |
| Two changes of parent | 2,268 | 152 | 4 | 2 | 2 |
| Also drop one ordinary split, cap 30 | 15,876 | 1,706 | 4 | 4 | 0 |

Among the 716 direct insertions, 536 consume one extra merged result and 180 consume neither. Both changed-parent schedules consume both. For the cap-30 experiment, relaxing a repair to any integer combination of unreserved surplus terms gives a necessary span test modulo two. In 1,522 cases a deficient tensor is outside this span. A further 180 pass the span test but still lack a signed occurrence. The four inventory survivors fail legal interleaving. This excludes only the specified deletion family. Whether cap 30 can be attained by other ancestry sets or reroutings remains open.


## EML recombination without a boundary return

[Driver](twentyeight/eml.py) · [Gate graphs, charges and failed cuts](../artifacts/campaign28/eml.json) · [Previous controls and lowering identities](campaign27_history.md#eml-recombination-of-two-signed-outputs)

Retain 16 inputs and the 16 Walsh outputs $Y_a=\sum_i W_{ia}x_i$ with $W_{i0}=1$. A fresh value and its signed owner arrive together. The owner stays through the last signed update using that difference. Count both operands and newly allocated values simultaneously. We replay the 37 and 43 arrival controls, the earlier stored-value and width-eight experiments and the 107, 129 and 24 histories needing one, two and three compressed segments respectively.

**Admissible pairs.** On a set of edited rows, compression of channels $a,b$ to a single linear combination with unchanged auxiliary data requires their restrictions to have rank one. Otherwise two independent changed directions could not be reconstructed from one scalar and unchanged values. All entries are signs, so this is equivalent to $W_{ia}W_{ib}=s$ on the edited rows for a constant $s$. This is a restriction on the chosen update model, since recomputing from edited inputs would enlarge the permitted data. Every product of two distinct Walsh columns is a nonconstant Walsh column.

Set $M=\{i:W_{ia}W_{ib}=s\}$. Charge both old outputs in forming
\[
 C=Y_a+sY_b-\sum_{i\in M}W_{ia}x_i=\sum_{i\in M}W_{ia}x_i.
\]
Use the complementary signed sum $D$ for recovery, returning $C+D$ and $s(C-D)$. All changed rows lie in $M$, so updates affect $C$ and the other fourteen ordinary outputs. A single patch pays nine additions or subtractions on entry and nine at recovery.

**Changing the pair.** First take $(0,j,s)$, next $(0,k,w)$ with $j\ne k$ and matching sets $M,N$. The four intersections each have size four. At the change the old stored half $C$ is current. Put
\[
 J=\sum_{i\notin M\cup N} x_i,\quad
 P=Y_k+wJ,\quad D=J+\sum_{i\in N\setminus M}x_i .
\]
Then restore $Y_j=s(C-D)$ and form
\[
 C'=C+w\left(P-w\sum_{i\in M\cap N}x_i\right)=\sum_{i\in N}x_i.
\]
Indeed $wY_k$ sums $N$ positively and its complement negatively. The $J$ term and $C$ cancel the negative part, and the debit removes the double contribution. Charge three operations for $J$, one for $P$, four more for $D$, one for returning $Y_j$, four debits and one final addition, totaling **14**. The direct calculation forms $D$ from scratch, uses $Y_k+wD$ and debits all of $N$, costing 18. Both versions consume $Y_k$ before $Y_j$ is returned. The compressed boundary never requires a full set of outputs.

If the product column stays the same and its sign changes, use a disjoint second pair with that product. Multiplication by the given nontrivial Walsh character matches the 16 columns in eight pairs, seven disjoint from the old pair. Choose the first in lexicographic order. Open it before closing the old pair for 18 operations. The two missing outputs are restored at their respective deadlines.

**Lowering and liveness.** Write $E(x,y)=\exp(x)-\log y$, $X(x)=E(x,1)$, $L(s)=E(1,X(E(1,s)))$ and $H(x)=L(E(x,X(x)))$. Since $\exp x-x\ge1$, this uses real logarithms on positive arguments. Compute $y+x$ as $E(x,X(E(H(x),X(y))))$ and $y-x$ as $E(H(x),X(E(x,X(y))))$. Each pays five gates for $H$ and four more. A new input produces $d=\mathrm{old}-\mathrm{fresh}$. Fifteen signed updates by $-W_{iq}d$ share one $H(d)$, so an arrival costs $9+5+15\cdot4=74$ lowered gates for 16 source operations. A patch with $n$ arrivals and boundary bill $b=0,14,18$ costs
\[
 (18+b+16n)\ \text{source operations},\qquad 9(18+b)+74n\ \text{lowered gates}.
\]
The verifier propagates every input coefficient at the source, follows the actual lowered edges and owners through their last uses, and requires 32 distinct final numeric roots. The tests independently check gate templates and reconstruct returned signed values.

* The 107 one-segment histories still fit peak 36. On all **129 two-segment histories** one change without a full boundary return fits 36. Across 1,418 direct, 1,418 shared and 210 disjoint trials, all reach 36. The chosen strategy saves four source operations and 36 lowered gates on 65 histories. The other 64 use disjoint pairs. For edits $3,4,5,6,7,8$, cut after the first edit and change $(0,1,-1)$ to $(0,12,-1)$. The bill falls from 132 and 768 to 128 and 732.
* On the 24 three-segment histories **every cut** has a side with a nonzero two-row minor for each of the 120 channel pairs. These are explicit residual directions outside the proposed one-dimensional span. The archive gives a failed side for each cut, and the tests check all products there. One complete return followed by one change suffices at 36. The first patch pays its full closing cost and the next its full opening cost. Returned roots carry across, so no additional numeric reload is charged. The retained unit at the boundary needs at most one extra slot beyond those 32 roots.
* Across the inherited 16-patch stream the bill falls from **1,284 and 7,356 to 1,276 and 7,284**. A direct cold initialization with sixteen independent fifteen-operation Walsh sums costs 240 source operations and 2,160 gates at peak 35, taking 16 inputs and the unit. This gives **1,516 and 9,444** including initialization. The archive fields `bill` and `cold` store lowered gates first. These are attained schedules and the minimum among the enumerated variants. General recombination or another cold transform could cost less.


## What are the new deep connections between the recurring lines that the past campaigns revealed?

These are proposals for XXIX. Each keeps the preceding finite check or bound.

1. **Jets, witness and signed retention.** An old degree-two parity resolves all 1,042 collisions. An unknown continuation destroys that parity distinction, yet three to seven binary digits of the terminal prefix recover it. The unpriced disclosure delay is harmless across 77 signed games while the holding cost is positive everywhere. Give the candidate game a choice between retaining the old coefficient and acquiring one extra binary digit at a time after the first deadline. Charge through the last attachment and impose the new timing at both replacements. In reverse use the actual signed action intersections, rather than recovery of the edit, to define the terminal precision thresholds on all 79 distinct endpoint cases. An unrestricted response index is a lower bound. Refute equality by two indistinguishable histories requiring different prices or disjoint optimal actions, or by a physical bit cost exceeding that index.
2. **Packing, RDIC and marked questions.** The 156 failures are certified within a single chart. In the 99 recorded triple witnesses every two can still share an action. Permit one named row coordinate in the early alphabet and compare a globally fixed coordinate to a chart-dependent choice. Allow the same fault across early and late reads, including repeated uses of the named bit. Find the minimum early row subset if one fails. In reverse transfer the 58 signed games to the clean and spent recursion with one wrong count, carrying every possible incorrect count from zero through the attached size. Require an admissible signed reply at commitment even if the remaining disclosure would identify the error afterwards. Check feasibility by actual common intersections, including triples. Failures are an unresolved within-chart group or a reachable received transcript with no common signed action.
3. **Pascal and the odd middle graph.** The unit-content signed cut excludes 426 of 463 edge exchanges, and one failed four-cycle example has an actual integer zero while the original path has only mixed signs so far. Rechoose the breadth-first tree by fundamental-cycle exchanges to eliminate both odd-graph zero cuts, preserving unsigned physical incidence, root and all-ones readers. In reverse test the seven passing Pascal four-cycle exchanges for complementary nonzero minors in the gap region outside the cone. Try simultaneous right-kernel and sign certificates over smaller gap sectors, keeping the tree choice public before erasure. A mixed sign alone is unresolved. A failure of a proposed public family requires a single positive content where each candidate loses some deletion.
4. **Cyclic series, Jones equality and physical phase windows.** Degree eight is sharp for the parity decision. Its cheapest witness gives 4 and 4 on the physical windows. The degree-nine marked term prices all twelve cases and distinguishes the windows. Give those two direct counters the same sign, first-test, survivor and paid-rebuild rules as the physical order menu. In reverse replace the formal substitution by scalar counters on only the active surviving masks. Require that a counter selected for the worst interval still resolves the necessary equality profiles. Charge the marker and all examined positions, then compare actual update gates and storage separately. Failure is a tied reading on histories without a common best order or a paid profile worse than the unassisted optimum.
5. **EML, stock and overlapping output paths.** Retaining a four-input intersection avoids four additions in 65 histories. Changing both split parents gives two stock schedules at 31 where merely inserting mergers never uses both outputs. Permit two changes of Walsh pairs on the 24 failed histories without the complete return. Add the option of keeping one rank-two partial output, then charge every inherited owner and every numeric return. In reverse enumerate six-split stock ancestries with two joins directly at cap 30, applying the signed surplus span test only when the proposed repair uses unreserved occurrences. Search over disjoint supports and shared parents separately. A rank obstruction rules out a specified compression. A missing consumed occurrence, forbidden intermediate collision or failed signed return rules out that proposed schedule. Neither test alone proves a global lower bound.

## Reproduction

Run at repository root with Python, a C++20 compiler and GMP including the C++ headers. Use a fresh temporary directory for the compiled solvers. Deterministic results and elapsed times are separate files. The archive comparison below keeps both originals intact.

~~~sh
set -eu
dest=$(mktemp -d)
for panel in jets witness marks packing pascal chiral stock eml
do
    python -B -m composition.campaign28 "$panel" --seconds "$dest/$panel-seconds.json" > "$dest/$panel.json"
    cmp "$dest/$panel.json" "artifacts/campaign28/$panel.json"
done
python -B -m unittest -v test_composition28_history
python -B -m composition.frontier
~~~

The [test suite](../test_composition28_history.py) includes direct fractional coefficients, the affine-cell classification and a parity decision lower bound, a second two-question signed optimization, an independent honest restoration search, exact cofactor identities and exchanged-tree zeros, direct trace counters, signed term occurrences and gate-by-gate verification of the EML examples. The most expensive campaign drivers rerun their previous controls. The 25-minor coefficient tables are regenerated in memory. The JSON files preserve sign totals, checks at held-out points, sample failures where present and enough parameters to repeat the computation.
