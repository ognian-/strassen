# Paying for a question before its context arrives

[Predictions](fiftyeight/observations.md) · [Study protocol](context/README.md) · [Reproducer](fiftyeight/observations.py) · [Data](../artifacts/campaign58/observations.json) · [Independent checks](../test_composition58_observations.py)

## Three disclosure dates on two actual rings

I expected a split, and found **three compatible successive minima**. Keep the two [physical rings](campaign57_north.md#paying-before-the-seam-is-disclosed), their $x^2y$ values and all 25 cut pairs. A message naming a class of cuts is sent before question one. Refine it before question two and again before question three. The encoder sees both cuts at the outset and sends a fixed sequence for those cuts. The receiver chooses the next site from the messages and replies. Require minimum expected depth separately for each cut, under fair independent request bits. A stop with no more queries can await the final disclosure to name the answer. Count distinct histories of messages at each date. Compare the minimum with only the first $d$ queries undisclosed and full information from then on.

| Modulus | Different tests | Fewest histories through 1, 2, 3 questions | Through the entire tree | Mean reads over uniform cuts, disclosed then after 1, 2 |
|---|---:|---|---:|---|
| 5, 25 or 125 | 3 | 2, 3, 3 | 3 | $6/5,\ 7/5,\ 17/10$ |
| 625 | 12 | 2, 4, 6 | 12 | $2517/800,\ 1337/400,\ 2837/800$ |

In the last column there is **no** early message. Pay a literal address plus its reply at five bits per read or one reply when preinstalled. Add the separate five-bit cut declaration for a literal complete answer. A minimizing first hidden question under the uniform law moves from outer northwest, bit 7, to inner northwest, bit 2, exactly when the fourth digit of precision arrives. The fourth digit also changes the possible decision degrees from 0 and 2 to 6, 7 and 8. In these tests the least real multilinear degree on requests equals the number of relevant sites, so each worst depth is sharp. North at six can be erased every time. This does not extend to [long strips](campaign57_north.md). At precision four the mean price for a single paid list of edits is a different earlier instrument, even when the four-bit address calculation happens to be favorable.

[Calculation](fiftyeight/_observations_north.py). Test subsets within each residue using the actual Newton table. Distinct residues separate by integral idempotents modulo $5^k$ on the finite ring, for example use the unit test and complement to select a residue. Retain the minimal impossible masks. A yes removes the queried bit from all terms, then removes supersets. A no removes every term using the bit. Expanding one minus the product of the complements gives the degree. For mean read cost minimize one plus the mean of the two residual costs on informative bits. With the cut concealed for $d$ reads minimize the same recursion on a vector of functions until the reveal, paying even for a cut that would already have stopped. The vector can wait if all its functions are constant. All expected read counts for fixed cuts are on the $1/1024$ grid.

A class permits $d$ common optimal reads if there is a common optimal root leaving both child classes compatible through $d-1$. Any extra cost at a reachable node increases the mean strictly. Enumerate these downward-closed families and take minimum partitions by peeling the class containing the least remaining member. Equal functions need never split. For the simultaneous test require the second partition to refine the first and the third to refine the second. Reuse the *same* first root in every descendant, the same second root per first reply and second class, then check every third class after both replies. The archive gives both types of minima.

Here is a compact witness at 625. Sort the twelve distinct lists of minimal masks lexicographically and use bit $i$ for list $i$, starting at zero. The first messages 3549 and 546 buy roots 7 and 2 respectively. Refine the former into 273 and 3276, with second addresses $(2,5)$ and $(2,9)$ in reply order. Refine the latter into 514 and 32, with second addresses $(\mathrm{stop},0)$ and $(\mathrm{stop},4)$. Only the first two children split again, into 257 and 16, then 3084 and 192 respectively. Thus one binary payment at each date suffices, with a third payment needed only on the first initial branch. Withholding that first payment until the second question already incurs $157/800$ extra reads on average for the uniform compromise.

## A four-input return to the digits

Use cuts $(0,0)$ and failed mask $263$. It occupies sites $0,1,2,8$. The original integer Newton problem at 625 succeeds on every proper subset and fails on all four. Map the first three bits to original edits 785, 809, 852 at the incoming list of 189 and the last to 916 at 190. These are selected *jointly* from the [checked simultaneous edit population](campaign57_northface.md). The full ten-input address contract therefore licenses every corner with all other edits off. Their price increment equals the number enabled. The fair optimal number of physical lists is $1+1/8$ by asking the first list first and needing the other only on a triple yes. The opposite order costs $1+1/2$. Four literal bit reads instead have fair optimum $15/8$ by early stopping at a zero.

Here the least degree of an actual interpolation polynomial is explicit, too. The integer nodes in order are $86,96,101,151$ and the values $0,0,125,0$. With the nonzero value requested and $s$ zero values present, the least degree modulo 625 is $s$ for $s=0,1,2$ and no degree works for $s=3$. The differences among the zero nodes all have valuation one at five. On evaluating a Newton expansion at successive zero nodes, its first $s$ coefficients in positions $j=0,\dots,s-1$ must therefore be multiples of $5^{4-j}$. Their contributions also vanish at 101. The next product has valuation given by the selected sublist of $(1,1,2)$ summed, so it admits a coefficient giving 125 exactly up to valuation three, while the full product vanishes. At all three lower precisions even the zero polynomial serves every subset here. There are 72 two-ring quartic faces in the archive over all 25 cut pairs, each with the $9/8$ list price.

Return this same four-bit word to the unnormalized length-seven Gray trajectory on axes $0,2,3,4$. In increasing order, the signal from bit six must be corrected by XOR of monomials with masks $1,3,4,8,13$. Exactly five lower terms are necessary in this basis by uniqueness of the Boolean expansion. The [four charts](campaign56_returnface.md) all pass the fresh 16-value comparison after their displayed corrections. On the enabled slice the result is the exact $abc$ script on the [signed face](campaign56_returnface.md#three-different-obligations). Returning a single accumulated bit from the three inner sites is necessary at the list boundary since the last site may be one. If the receiver wants only the signed readings and knows the enable separately, a final $c$ suffices and the product need not survive. This intervention distinguishes a read, a retained decision and an invertible chart. The raw Gray failures and the [whole-trajectory inverse hazard](campaign57_grayjoint.md) remain.

## Radius tolerance and legal successors

Keep [the same moving radius](campaign57_rights.md), $x=2r-\sqrt{n+1}$, $h=r\bmod4$, and $x'=3x/2+d$ with $d\equiv2h'-3h\bmod4$. All intervals are open. Compare $|x|<1$, $|x|<5/4$ at every date, or translate the first band by $\pm1/4$ in error units at every date. The last choice is an offset in the report's rounding seam. Separately impose a new legal successor rule **from the disclosure date onward**, disallowing odd after odd. This rule acts on letters and leaves the original all-ones arithmetic guard of value one intact.

[Finite rights](fiftyeight/_observations_guards.py) are exact sets of continuations of specified length. Four past letters give 228 possible histories in the original regime, 256 after widening and 232 with either shifted seam. Store integer endpoints in units $1/(4\cdot 2^j)$ and propagate all legal translations. The congruence and clips allow only $|d|\le4$. Drop zero-width pieces and concatenate the four suffix bitsets. The [finite lift](campaign57_rights.md) applies because every accepted path has interior. This calculation fixes a terminal length and does not assume each guarded word extends.

| Suffix length | Original classes | New guard | Both on the same histories | Wider | Earlier or later seam |
|---|---:|---:|---:|---:|---:|
| 1 | 3 | 4 | 5 | 1 | 3 |
| 2 | 14 | 13 | 21 | 1 | 14 |
| 3 | 77 | 55 | 89 | 2 | 66 |
| 4 | 111 | 78 | 111 | 25 | 112 |

At length two, learning the guard only after discarding the history raises the fixed memory from four bits for either disclosed guard to **five**. Shifting the seam preserves the count 14 but common histories number 216 and their joint classes already cost **six** bits for either one specified offset versus the original (50 classes). At length four on that intersection there are 135 joint classes, against 101 and 98 separately. Even the widened tolerance, which merges every past through length two, first splits an old equivalence at length four on this population. The archive records the first disagreement in each direction as a pair of legal histories, their old and new bitsets and the smallest distinguishing suffix in base four. The length-one prediction of a guard effect before a tolerance-induced split holds here. Neither monotonicity of language size nor the old arithmetic guard alone determines the right memory.


## Six-bit prices and a placement obstruction

[Free stopping](campaign56_firstballs.md), $a=1/2$, one error or flag, arbitrary Boolean questions. For **every** $0\le p\le a$ and $u\ge0$ the exact price is the minimum of the following expressions. Write $r=\min(p,a)$ to retain the same upper offers above this region.
\[
\begin{gathered}
 6r,\quad10u,\quad6u+2a,\quad
 \max(9u,5u+2a),\quad\max(p+7u,3p+u+2a),\\
 \max(p+4u+2a,3p+u+2a,3p+4u,4p+2u),\\
 \max(9u,6u+2r),\quad\max(9u,4u+3r),\quad\max(8u,2u+5r),\\
 r+9u,\quad r+\max(8u,6u+r),\quad
 r+\max(2p+u+2a,p+6u,p+3u+3r).
\end{gathered}
\]
The first terms are protection or stopping, ordinary exact coding, and reading every bit once, followed by the [ordinary and mixed placements](campaign56_firstballs.md). The four-leaf offer is the [crossed placement](campaign57_observations.md#boolean-responses). The next three use ordinary groups of 3 then 1, just 3, or just 1 with [parity](campaign54_paths.md) and pay $r$ on any bits left after full agreement. The final three reserve one bit and use the five-bit theorem. Zero fees are covered by the zero candidate.

For the minimum positive candidate $V$, cap each of $P=p/V,U=u/V,A=a/V$ at one. Then $P,A\ge1/6$, $U\ge1/10$, and $P\le A$. Each displayed maximum has at least one branch worth at least one in these units. Capping preserves every such linear test. The [exact clipping calculation](fiftyeight/_observations_six.py) takes the union of the corresponding halfspaces within each condition and intersects successive conditions. A vertex newly introduced by a cut lies along an edge sharing two old faces. Store integer homogeneous coordinates. Over a cell allow each leaf $(i,j)$ the largest integer diameter with $iP+jU+dA<1$ at **some** vertex. This relaxes every prospective strict improvement, even when different leaves use different vertices. The [population recursion](campaign56_firstballs.md#optimality-and-the-first-lengths) rejects all **13** final cells below 64 clean inputs. This is a covering certificate and does not count regions of differentiability.

Above $p=a$, the same attempt encounters capacity 66 at normalized $(18,12,17)/102$. Here is an explicit limitation of population arguments at exactly those relative prices. Consider a conditional list with three clean inputs and eight spent. In units $(p,u,a)=(18,12,17)$ the population bound permits total cost **46** by an ordinary split into two seven-word leaves. Send the eight spent inputs four each way. Both leaves must contain the same three clean words. No actual list of eleven distinct words can achieve even **47**.

Indeed at budget 47 a protected opening leaves 29 per child, hence at most four words each by the same count recursion. An ordinary opening leaves 35, permitting seven words only by stopping at diameter two. Any further question leaves at most four words total across its children. The two leaves must both have size seven because three inputs occur twice. Every diameter-two family of seven in the six-cube is a full unit ball. Translate one point to zero. The weight-two sets intersect pairwise, so are a star or a triangle. Any weight-one point lies in all of them. A triangle gives only four total, and the large star gives precisely a ball, as does the absence of pairs at equality. Distinct unit balls meet in at most two points. Thus even three common clean points force coincident leaves, impossible. Taking eleven points in two adjacent balls gives a finite control of cost 51 by guessing their differing bit fairly and using their common centre on the other five. This is a strict obstruction on a revealed residual problem. The whole six-bit price above $p=a$ is still open.

## Two noisy transverse tests

On [the original urgent family](campaign55_inspectionword.md#a-family-forcing-both-types-of-growth) there are $m$ lows including urgent $L_0$, and $m$ highs. One error is shared by all questions. The first is free, the rest cost one, and budget is $100m$. No terminal act serves mixed groups. On the honest urgent path pay by date two. All spent lows can still pay via the third act. Allow two arbitrary group questions on each path in addition to unlimited singletons. My bounded-depth forecast fails. The exact worst number for $m\ge3$ is
\[
                        \lfloor m/2\rfloor+4.
\]
Compare $2m+1$ without a group question and [$m+3$ with one](campaign57_observations.md#incidence-and-one-transverse-inspection).

Set $j=\lfloor m/2\rfloor$. Ask low versus high. On low assay $L_0$ immediately and pay low if affirmative. Otherwise the reported side consists of clean members, possibly with spent $L_0$ after its negative assay. Opposite members are spent. In the new group ask for all clean members together with $j$ opposite ones. On yes, test those $j$ one by one and verify any positive once. A confirmed opponent has spent the error. On no, every survivor has spent the error. Assay the remaining $m-j$ opponents without repetition. Use the late third act when needed. This takes at most $j+4$. [Direct replay](fiftyeight/_observations_incidence.py) checks every marker and bad date at ten sizes, enforcing the actual eligibility of the third act. Literal memberships cost $4m$ bits for the two subsets on a path or a shared rule with the side reply and public $m$. Pay also for installation of both second subsets if storing a complete literal policy.

**Lower bound.** Suppose depth $j+3$. Follow negative singleton answers, branching on both group replies. An eliminated member requires at least two negatives on that member minus the number of conflicting group replies, regardless of assay order. A clean group member before a group split therefore needs a total of three negatives across the two children for elimination in both. A spent member needs one. Earlier negative singleton assays count separately against both path budgets. A tight budget spent entirely eliminating one group cannot leave a clean opponent if the last required negative comes at the end. Changing that answer to positive leaves both groups feasible.

Every such branch must use both group tests. With no group test one needs $2m$ negatives. With just one group reply one needs $m$ negatives, possible within budget only for $m=3,4$. Equality uses one per member of a single group, with the group reply against every member. If the group test comes last its other child cannot finish. If it comes earlier any clean opposite member gives the last-positive contradiction. If none is clean the other reply agrees with everybody, wasting this test and leaving too few negatives even with one more group query. These arguments also preclude stopping before taking the required tests.

On the first honest urgent reply no high can remain clean, since it could mimic the second reply. Thus the first test is either the urgent singleton or a group whose urgent answer contains only lows.

* **Urgent singleton first.** Follow no. Ignore intervening singleton negatives in counting clean and spent after a hypothetical first group reply, charging them instead against the $j$ remaining singleton slots per complete path. Write $h,l$ for clean high and low counts there. The two possible replies split the respective totals $m,m-1$. The urgent marker is spent on exactly one reply. A child eliminating highs needs at least $h$ slots. If both children eliminate highs they need at least $m+2h$ in total, versus $2j$ available. For lows the bounds are $l$ and $m-1+2l$ plus the possible spent urgent marker in the latter sum.
* If $h>j$, both children must eliminate lows, forcing $l=0$. On the opposite first-group reply $m-1>j$ clean lows force both children to eliminate highs. This is impossible for odd $m$. For even $m$ it requires $h=m$ and both budgets tight, entirely spent on highs. At least one child contains clean lows. The final necessary singleton in it can be answered positively. For clarity, an early high singleton before the second split could not serve both tight budgets since each high needs a negative on only one of the children. The same observation applies to tight spent eliminations below.
* This leaves $h=j$ on both replies at even $m$. Neither reply can have $l>j$, since then both children would have to eliminate highs. Choose the reply with $l=j$. Its children must eliminate different groups. Both are tight. No singleton beyond the initial question can precede this second split, because it would spend in one child on the wrong group. Every clean low must disagree with the child eliminating lows, hence remain clean in the one eliminating highs, again a last-positive contradiction.
* **Group first.** Suppose the urgent answer contains $a$ lows. On the opposite branch all highs are clean, so both children of the second split must eliminate lows. They need $3m-2a$ negatives in total versus $2(j+1)$. Hence $a=m$ or even $m$ with $a=m-1$ and equality. Equality leaves a clean high in at least one child. No prior singleton fits both tight budgets since the single initially clean low on this branch could be assayed once before the split but still leaves a necessary negative after it, and each spent low needs a test in only one child. This rules out equality.
* On the urgent branch now all highs are spent. If the next question is the second group, the honest urgent answer must eliminate all highs. Its opposite retains all highs and at least all $m$ initially clean lows as candidates, too many. Thus assay $L_0$. On no, $m-1>j$ clean lows force both second-group children to eliminate highs. They need $m$ negatives across $2j$ slots with the same tight last-answer contradiction.

The use of only two groups is substantive. [Independent deadlines](campaign56_markerdates.md) with arbitrary positive fees retain their separate complexity question.


## Directed harmonic edits

A common strict reduction on all 42 exchange phases and all eight labels, **if it exists**, has a coordinate of Boolean algebraic degree **six**, the maximum possible on a seven-bit permutation. More strongly at least 64 of its 127 nontrivial output parities have degree six.

Write $g$ for a candidate address permutation and $D(x)=g(x,0)\oplus g(x,1)$ for lower raw address $0\le x<64$. The [phase difference constraint](campaign56_commonorbit.md#a-sharp-distinction-when-phase-is-hidden) says the 42 residue sums of $D$ must all be the same nonzero vector $e$. The fresh full 336-word test rechecks rank 41 on the repeated difference space. For any output parity $v$ with $v\cdot e=1$, the 42 residue sums of $v\cdot D$ must be all ones. Apply this linear operation to the truth vectors of every squarefree monomial of degree at most $d$ on six bits.

| $d$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Rank | 1 | 7 | 20 | 33 | 39 | 41 | 42 |
| Rank after adjoining ones | 2 | 8 | 21 | 34 | 40 | 41 | 42 |

Thus even degree four cannot work for this derivative. A top-axis difference removes at least one degree. Each nonconstant output parity is balanced, with even weight, so has degree at most six. Equality follows. This tests a necessary condition at arbitrary directed prices. Degree five feasibility for one derivative by itself grants no address permutation.

For the repeated digit signals, swap only raw addresses of equal orientation and the same lower residue modulo 11. This preserves **all** 440 transformed sign words literally. Greedy swaps with nonincreasing directed and cyclic charges take the earlier $(2540,280)$ to **$(2388,258)$**. Both bills are evaluated on the returned address list. The [reproduction](fiftyeight/_observations_harmonics.py) checks the tariff without claiming optimality.

For B message 7 phases zero and seven the previous support 24 cannot be improved through directed cost **976 in the one-exceptional-coordinate family**. A strict reduction there requires an odd number of top toggles. One and three were excluded by [LVII](campaign57_observations.md#hidden-phases-and-directed-edits). At five, excess $4\partial U\le80$ requires at least five internal edges, hence a square with one neighbor. Indeed a bipartite graph on five vertices with five edges contains a four-cycle. A fifth vertex sees at most one corner from outside. Minimizing over the 3,840 placements gives support 24 on each phase. Odd cardinalities seven through half have larger boundary by the earlier [cube cut recursion](campaign56_axischarge.md). As a separate pilot, all 31,680 connected five-sets also give minimum 24 at phase zero. The explicit two thirteen-toggle witnesses now give a strict reduction on both at **1128**, with supports 10 and 16 and cyclic charges 290 and 298. They were found by requiring the edited sign to be a fixed character times a function on four coordinates and paying for disagreement with the majority choice on each two-dimensional fibre. The archive checks their exact costs and transform directly. General permutations remain bounded only by the earlier 964 exclusion and the new upper witnesses.

## Clean expected depth under a persistent cap

On B with the positive prior and physical digit order, retaining the [primary-then-validation rule](campaign56_momentguard.md), require a clean primary ending by four and protection against one persistent fault by eight. The exact minimum **clean weighted numerator is 135 over 40**, between the unattainable 131 and the [pilot's 155](campaign57_observations.md#hasse-support-and-primary-digits). Start with register zero. Validation of the returned tree under transient and persistent faults has worst depth eight in both cases. The respective truthful weighted numerators through the validators themselves are 242 and 255. Optimizing primary depth does not minimize these separate prices.

[Proof by finite recursion](fiftyeight/_observations_digits.py). Use the 20 messages, full 25-register continuations, and $X,U$ for compatible and unspent messages. An answer compatible with mask $M$ leaves $(X\cap M)\cup U,U\cap M$. For the primary use $U$ alone to stop when there is one symbol. Compute an exact optimistic clean weighted continuation first. On an informative binary split add the cost of reaching that digit times total compatible clean mass, then the two children's costs. Earlier constant clean digits still cost. In this optimistic calculation they can be moved to just before the first useful read of that register. If none follows they can be dropped.

Try primary roots in this order, bounding the other child by its clean optimum. A root requiring preparatory clean constants could alter validation because it exposes new errors. The search specifically records any such root that would enter a competitive branch. There are none. Test leaves by the full validator at remaining budget. Here a bit constant on *all* compatible inputs can be simulated as true without violating the one-error guarantee, still paying advancement through it. The next informative bit in each register is therefore sufficient. A budget of $b$ requires
\[
  \#\mathrm{symbols}(X)+b\,\#\mathrm{symbols}(U)\le2^b
\]
by padding transcripts to full length and using all single error locations on one representative per fresh symbol. This is safe even if an uninformative padding bit is not physically read. A full branch-and-bound pass reaches 24 leaf feasibility tests and rejects four. The minimizing primary was separately run through the original exact physical validator, including every possible changed reply.

**Ten switches.** Extend the [nine-switch parity record](campaign57_marktails.md) at the low switch with weight 1673. The complete word in low-input order is
\[
 (1673,761,225,239,7,3,15,11,7,3).
\]
Its paid inverse degree is exactly five. Rebuild allowed physical mark pairs, evaluate all 1,024 measured words and reduce by parity times low monomials as before. This word fails cap four. Over all words the optimum narrows to **four or five**. The first-10,000 pilot is still partial.

**Integer projections.** Return to the fixed [length-223 branch](campaign56_facetreset.md). For each retained five-row normal $h$, maintain the two exact count residuals, highest retained moment and normal value. Use the parity-sorted support of the remaining normal column entries at those exact counts. Additionally compute an integral modular support table
\[
 S_i(r)=\max_{\delta=-1,0,1}\big[S_{i-1}(r-\delta V_{ik})+\delta\, h^\top V_i\big],
\]
where $k$ denotes the highest remaining moment and $S_0$ is finite only at zero. Use both signs and moduli 89,13 if 26 is omitted and 29,13 if 89 is omitted. The negative sentinel exceeds in magnitude every attainable sum by the cofactor bound. At position 193 of the omitted-26 branch these tests leave 5,093 versus 5,101 previously. They reach 12,930 after position 191. Omitting 89 leaves 6,165 at 199 versus 6,171, then 16,126 at 198. These are surviving suffixes under necessary tests. We stopped after exceeding 10,000 before the next expansion. No feasibility or exclusion follows, and the 225–623 bracket remains unchanged.

For the [dense controller comparison](campaign57_observations.md#hasse-support-and-primary-digits), an additional storage control is a fixed-width sparse loader with per-legal-code literal key and output. Even before its 38 command transitions, storing one representative per state among seven-bit loads costs at least $14\cdot88=1232$ or $14\cdot108=1512$ bits with direct seven-bit state names. This is still above 48 and 80 bits for the literal schedules. Allowing a programmatic loader, shared implicit layout or cheaper update arithmetic removes that argument.

## Singletons and reliable pairs

[Four-edge problem](campaign56_threeedges.md). With trusted base, **any fourteen reliable pairs suffice**. The proof actually requires only the positive conditional covariance property, including strict positivity inside a connected component. It does not need a common component structure in the two models.

Use $D=I+C$ and common known scale. Consider a four-set on which only one diagonal $d$ changes while all six pair minors are reliable and equal. The other three axes have identical block $M$ in the nonnegative gauge. Let the cross vectors be $x,x'$ with $d'>d$. Write $w=M^{-1}x$, $w'=M^{-1}x'$. Both are nonnegative by regression in the inverse M-matrix model. Each $x_i'^2-x_i^2=(d'-d)M_{ii}$ is positive, so all three are connected to the moved axis in the larger model, with $w'_i>0$ by the [strict returning-walk property](campaign56_threeedges.md#a-positive-expansion-at-every-component-size). Taking the difference of the two Schur complements gives the determinant difference divided by $(d'-d)\det M$ exactly as
\[
 1-\sum_i M_{ii}\frac{w_i+w'_i}{x_i+x'_i}<0 .
\]
Indeed $x+x'=M(w+w')$ and strict Cauchy bounds each denominator by less than $\sqrt{M_{ii}}\sum_j\sqrt{M_{jj}}(w_j+w'_j)$. This two-point proof avoids any assumption about intermediate conditional signs.

Between two compatible reconstructions at most two singleton values differ. With just one difference, at least four four-sets using it avoid the unavailable pair. With two, among the eight using exactly one difference, at least four avoid that pair. Each such reading must change, contradicting at most two changed four-sets. When all singletons agree only the missing covariance can vary. In each of six four-sets through that pair, condition on the other two. The determinant now depends strictly on the remaining nonnegative conditional covariance, since its square changes. This proves uniqueness. [Finite incidence check](fiftyeight/_observations_rdic.py) confirms every omitted pair and finds no two omissions meeting this sufficient combinatorial test. This does not exclude thirteen. The [four-edge star swap](campaign57_observations.md#retained-actions-and-a-fourth-forest-edge) still shows why the four-sets are needed even with every pair.

There is also a smaller local storage cut for **original-list-only** writes. Require a local act at the site of observation, selecting an original flip or skipping it. An activated flip requires exactly the original incoming list, so on legal activations only one installed flip is possible for a deterministic controller of that list. A sink contributes no downstream recoloring. By the [complete list support census](campaign56_jointread.md), every nonsink read has support at most three. Its original-list indicator thus has degree at most three. The selected fixed marginal has degree at most two, and a separate enable adds one, giving **at most six**. This differs from a new live flip on a changed list, for which the upper eight stands. On the [signed face](campaign56_returnface.md), 64 selectors still meet all signed equations, 16 also pay the correct bill, and one reproduces the exact script. Buying the enable at a fourth physical site in the order of the four-input return requires one bit carried past the earlier list for the prescribed product.


## Three returns remove two price ranges

In the [Busy, job-start model](campaign57_observations.md#three-tariff-intervals-without-an-emergency-clause) retain $(2,3,3)$, unresolved $\{1,2\}$, caps $(2,1)$, $w=g=h=0$. For **any** number of returns at least three, $f\ge1$, and outside quote $5+f+\min(\lambda p,p+D)$ with $1\le\lambda\le4$ and $D\ge0$, strict advantage is exactly
\[
           p>\max\{(1+2f)/\lambda,\ 1+2f-D\}.
\]
Thus at $f=14/13,D=80/39$, either the fixed slope three or the next slope four leaves only $(43/39,\infty)$. Against the original single slope one the surviving interval starts at $41/13$. The lower two of the [three former intervals](campaign57_observations.md#three-tariff-intervals-without-an-emergency-clause) disappear together.

[Proof](fiftyeight/_observations_faces.py). Store the current legal layout and purchased arms. On a return charge every new start up to interruption and then up to the new layout. Combine immediate service, completed outsider and all continuation rows by maximum. Discard policies dominated coefficientwise in this maximum and recurse. At three rounds, writing a row $(a,b,c)$ for $a+bp+cf$, the six surviving maxima are
\[
 (3,2,3)\vee(6,5,2),\quad (3,4,3)\vee(3,6,2),\quad
 (3,4,3)\vee(6,4,1),\quad (3,5,3),\quad
 (4,4,3)\vee(4,5,2),\quad (6,0,3).
\]
Each of the first five has a branch at least $5+f+4p$. Longer service restricted to the first three rounds cannot evade the same alternative. Conversely repeat $233\to323\to322\to232\to233$, serving on any interruption, at most $6+3f$. This proves the claimed half-line. The [First comparison](../artifacts/campaign58/observations.json) uses the same caps and nomination choices. At the example fees no strict interval survives for First after three rounds, through the six tested, even on increasing the quote's first slope to $k+1$ at round $k$. The identical single-service baseline is used throughout. Neither result bounds the maximum number of intervals with unrestricted tariffs.

## Price changes at the first retirement

Write the price of an endpoint surcharge test as an integer $v$ and a 2,048-bit table. Bit $S$ indicates whether charging one more on every terminal mask in $S$ raises the price. A leaf has zero plus its incidence row. Shift $v$ by the new move bill, and separately by the number of newly moved names, retaining the already moved live names. At a service minimum intersect the bits of tied minimizing children. At a hostile maximum union the bits of tied maximizing children. The same one-unit gap as in the [original proof](campaign57_observations.md#paying-to-exclude-a-terminal-mask) discards strict losers. This proves an exact algorithm on **every** stock without constructing any sets of reachable endpoints of optimal policies. Its table width is constant here because the retired masks number eleven. Physical state complexity is separate. For general $z_i\in[0,1]$ use the largest threshold $t$ for which $S=\{i:z_i\ge t\}$ raises the unit price, adjoining zero as a fallback. This follows by thresholding every max and min on the equal-price subgraph.

[Literal tests](fiftyeight/_observations_union.py) retain terminal masks, single-price comparisons and both announcement modes on the 37 archived stocks. Full tables were newly evaluated on ABABA and both two-date ABBA installations. On ABABA every first seat ties at $(2,2)$ for moves and names when no particular penalty is declared. Yet the 2,048 possible surcharges raise the hidden move optimum in 1,016 cases and the name optimum in 800. Announcing the second loss when the first occurs reduces those counts to 640 and 512. The name-minimal sets, as integer masks of terminal classes, change from
\[
           \{144,232,640\}\quad\text{to}\quad\{144\}.
\]
Thus the $4,7$ pair still costs one unit after early announcement for **both** prices. The $7,9$ pair loses its force. Every opening seat was tested for both objectives against 144.

On ABBA with one flexible lane the two individual forced masks 4 and 8 give 1,536 costly sets under all four contracts. With two flexible lanes, hidden charges give $(2,1)$ with **64** costly sets for moves versus **1,992** for names. Early announcement changes the prices to $(1,1)$ and the counts to 1,904 each. The cheapest name coalition still has size one, but the singleton list falls from $4,8,9,10$ to $4,9$. Timing changes which requests must be retained, even for an unchanged cheapest size. The literal game uses a single policy per revealed surcharge. Requiring simultaneous optimality before that surcharge is named would need a further prefix test.

## A star criterion at exhausted supply

Fix integral additive prices on all $q$-subsets, one active ordinary client per vertex of a $d$-leaf star and one edge client of deficit one per edge. An edge fails iff its endpoints' excesses sum to at least zero. Suppose $\binom nq=2d+1$, so every available subset must witness exactly one private failure. Here is a necessary and sufficient condition, sharpening [the degree test](campaign57_observations.md#a-finite-supply-obstruction-to-the-graph-formula).

Choose a $q$-set $T$, $a$ of its members and $b$ outside members. Form the $a b$ sets $P$ obtained by a single exchange between these chosen groups. Require $a b=d$ and a matching of all $P$ to distinct sets $W$ outside this rectangle and $T$, each differing by just one exchange from its assigned $P$.

**Necessity.** The centre's private ordinary subset $T$ is its unique maximum. On an edge-private subset the endpoints have excess zero, since neither can fail alone. A leaf's ordinary failure cannot have centre excess zero, since then its incident edge would fail too. By exhaustion the centre's zero sets are therefore *exactly* the $d$ edge subsets. They are second best, obtained by exchanging a cheapest selected member for a dearest unselected one, with all equal-price choices available. These form the full rectangle. Each leaf in turn has a unique positive maximizing $W$ and a zero on its own $P$, so the same exchange argument gives the required matching.

**Sufficiency.** At the centre give prices 4 on the $a$ cheap members, 8 on the other selected ones, 2 on the $b$ outside choices, zero otherwise. Take cap equal to the price of $T$ minus two. Only $T$ has positive excess, the rectangle is zero, every other excess is at most $-2$. At the leaf for $P,W$ use price 8 on their common members, 5 on $W$ alone and 4 on $P$ alone, zero otherwise. Cap at $8(q-1)+4$. The only positive is one at $W$, with unique zero at $P$. Every other excess is at most $-3$ since dropping one common member to include both distinct ones costs three relative to $P$. This absorbs the centre's excess of two. Uniform shifts of site prices with corresponding cap changes give positive prices if desired. All deletions have private witnesses.

At $(n,q,d)=(6,2,7)$ the degree bound allows eight, yet seven cannot be $ab$ with $a\le2,b\le4$. At $(7,2,10)$ the full $2\times5$ rectangle **works**. [The price tables](fiftyeight/_observations_lifts.py) give all private failures, using even the smaller common leaf price six on the archived matches. For those matches $a=q$. If the centre set contained both exclusive leaf members but lacked one common member, $W$ itself would exchange one member of $T$ for a chosen outsider and belong to the rectangle. This is impossible. Thus the smaller price still makes the leaf excess at most $-3$ at $T$. The general helper uses eight when $a<q$, also checked at $(6,2,4)$. The construction also works with unused subsets on the checked $(5,2,4),(6,3,9),(7,3,12)$ panels. Nonexistence of such a rectangle with unused subsets does not prove infeasibility.

On the [real three-root permissions](campaign55_triplegate.md), keep the old per-pair discount losses $1,48,18$. If a first signal requires preserving two permissions through a common label and a second signal can name either incident permission, the necessary losses are 18,48,1 for A,B,C. An early two-root commitment before that label is known cannot preserve all three incident pairs over the three possible messages. In fact no distinct messages can share an installation with zero incident loss, since any two stars cover all three pairs. This costs three first histories, two bits in fixed length. This comparison concerns prepaid distinct pair optima. It makes no claim that simultaneous gate sharing is feasible.


## Buying a poll before the event

Use [the one-survivor schedule](campaign57_observations.md#locking-a-survivor-before-disclosure), with an installed optional poll immediately before the middle move revealing whether the double request $c$ occurs. The poll choice precedes that disclosure. Retain requests $A$ for 4, $B$ for 5 and $c$ for 2 and 5, free choice of the initial pair, both finite weight systems, unchanged initial loss tariff and target purchase $f=25$. Let $n$ dates have quota $L$ on $c$ and $L/n\to\rho\in[0,1]$. Write $a=9t$, $t=u$, and assume
\[
  0\le h\le\min(4t,6-9t,(9-9t)/3),\quad t\ge0.
\]
Then the minimax limits per date are
\[
 \begin{array}{ll}
 \text{every requested poll costs }h&
   \min\{(9+a)\rho,\ h+2a\rho,\ a+h\},\\
 \text{only a requested positive costs }h&
   \min\{(2a+h)\rho,\ a+h/2\}.
 \end{array}
\]
At $t=h=1/2$ the first rule has breaks at **$1/9$ and $1/2$**, the second only at $1/2$. Installation and one loss stay bounded. The date at which the receiver learns $c$ is identical.

**Upper bounds.** Lock 5, start at 4. Without a poll return to 4 before every final disclosure, paying nine late per $c$ and at most $a$ per return. Alternatively poll every date and set the mutable position to 2 on $c$, 4 otherwise. There are at most $\min(2L,n)$ switches. For positive-only billing a quota above half might contain a long run of positives. If the total count is $l>n/2$, there are at most $2(n-l)+1$ switches, so $h\le2a$ still gives the stated upper limit.

**Lower bounds.** A first $c,A$ forces a sale within two steps and locks 2 or 5. This costs only one quota and bounded endpoint terms. An initial loss incurred once cannot reduce the lower bound. If 2 is locked, alternate $A,B$ to force at least $\min(13t,6)\ge a+h$ per switch. For lock 5, start a block from mutable position 4. The actual late charge from 4 to 2 on $c$ is nine. A switch on a known request costs at least $a$. A pre-final position other than 4 on $A$ costs at least $a+h$ including the earlier moves. These are [vertex inequalities](fiftyeight/_observations_transport.py) on the original positions, since the two early charges agree and $D$ satisfies the triangle inequality. If a target is purchased, force $A$ at cost at least 25. This dominates the required charge and restores 4. The adversary can simulate all pre-disclosure choices of a deterministic receiver.

For ordinary billing while the remaining horizon $N$ exceeds twice the remaining quota $l$, answer a paid poll with $A$, costing at least $h$. If unpolled and the pre-final position differs from 4, ask $A$ as well. Otherwise give $c,A$, costing at least $9+a$ and consuming two dates and one quota. If quota is exhausted, this already gives $(9+a)L$ up to bounded terms. If the dense phase is reached first, each sparse period has paid at least $h$ per date plus $2a$ per consumed quota since $9-a\ge2h$.

In the dense phase $N\le2l$ use blocks with at most half the dates carrying $c$. If the receiver prepays for $A$'s alternative by moving away from 4 without polling, issue $A$ for at least $a+h$. Otherwise issue $c$ for at least $a+h$, either by a poll or late. Next issue $A$ for at least $a+h$ if polled or the unpolled pre-final position differs from 4. If instead the receiver returns to 4 unpolled, force a second $c$, then two $A$'s. The four dates cost at least $3a+9+h\ge4(a+h)$. Every complete block restores 4. At most three boundary dates are lost. At the sparse-to-dense join this pays $hn+2aL$ up to constants, or $(a+h)n$ if dense from the start.

With positive-only billing spend any extra sparse dates on $A$ and then use the same dense opening. On the second date after $c$ simply force $A$ for at least $a$. Thus a pair costs $2a+h$. This completes the asymptotic proof, including zero-density by nonnegativity. The finite cross-check is a restricted two-position game only, through twelve dates. It is not being used for the general lower bound.

## All graph holdouts

The [earlier truthful failure on graph 3](campaign57_observations.md#distinct-paths-discovered-with-one-graph-hidden) disappears on **all 28 deletions** after removing information. The key is an endpoint times 16,464 plus a label index $8j+l-1$ below 16,464. Use the integer quotient alone. Generate the same six-step paths and frozen endpoints, including those retained after a disabled arc. Every label on one path now gives the same answer. The physical endpoint includes the marked state above 428. Dropping that mark is a different experiment.

For every order and both half menus, the 27 training rows collapse to the same **six** distinct complete rows whichever graph is withheld. The held graph always has a retained twin with its correct installation decision and side. This includes both pairs of positives. Fit a deterministic tree to training rows only. Its correctness on the twin extends to every possible replacement history of the held graph. This is post-fit verification on a fixed population. No assertion is made for a new graph outside it.

| Old prefix | Residue fixed / adaptive | Full fixed / adaptive | With slots at smaller cap, residue / full break-even with one label |
|---:|---|---|---|
| 2,713 | 9 / 5 | 6 / 4 | 1 / 3 |
| 2,809 | 9 / 5 | 7 / 4 | 1 / 3 |
| 10,041 | 6 / 4 | 6 / 4 | 2 / 10 |
| 10,073 | 8 / 5 | 6 / 4 | 3 / 10 |

[Exact menu calculation](fiftyeight/_observations_exchange.py). Equal training partitions are interchangeable up to the number of distinct paths bearing them. For the fixed menu require at least three differences per opposite pair. More than three copies of any partition are unnecessary. For adaptive queries keep clean and spent six-row sets and remaining multiplicities. Every answer is one partition block or the empty block for a novel answer. A clean row inconsistent with the reply becomes spent. Test depths in increasing order and assign a fresh distinct physical path on each occurrence. The result is exact on this quotient and menu. Extending beyond this domain or retaining extra label bits may change the minimum.

Each installed address uses 17 bits and responses use ten bits per row with two more for its decisions. Each instruction stores two six-bit masks, a mask of the used addresses and a four-bit next position. Charge every 24-bit table word, $27$ checks per installed position, one access, one division, six comparisons and the instruction search per read. Audit both [original caps and pointer tariffs](campaign56_sidebanks.md), and charge discovery on 27 rows at either one or eight labels per position. For instance the sparse forward full menu loads and verifies in 296 units, pays 50,625 for a one-label survey, and costs 52 per online graph. Its smaller-cap strict break-even with slot charges is three sweeps or 17 with all eight labels surveyed. These are declared operations. The 105-triple paired measurements remain the archived controls only.


## What are the new deep connections between the recurring lines that the past campaigns revealed?

* **Information at the receiver changes its meaning with the date.** A useful common label on the two-ring test is a common *future optimal root*. It is not necessarily a common truth table. Replacing the next question with a physical list on the four-axis restriction turns the same predicate into a $9/8$ read bill. In the reverse direction, use the actual two-list branches as mandatory first queries on longer strips and compare their best common mean with the singleton trees. Transfer the nested receiver test to the damaged-lane game, requiring the same first action under two unseen coalitions. The control will keep both singleton surcharges individually disclosed.
* **A missing dimension can improve certification.** Erasing a free interpolation coordinate leaves all decisions unchanged, yet eliminating the exchange label converts the earlier held-positive error into a literal training twin. Try a deterministic withheld endpoint prediction on a new graph family trained with the phase retained or removed. Return any first broken twin to the ring game by withholding its distinguishing address and checking a genuine obstruction instead of comparing only degrees.
* **Counting becomes sharp only under realizable placement.** The clean and spent population relaxation permits two seven-word leaves sharing a triple. The real cube excludes them. The exhausted star instead gives an exact incidence criterion by pricing one-exchange neighbors. Apply a matching lower bound to the four spare words at a true mixed-price gap, and conversely restrict the star's leaf witnesses by measured receipt neighborhoods. Keep the population and unrestricted-price controls. The urgent-marker test displays a separate chronology obstruction even when group membership can be assigned arbitrarily.
* **Two-sided comparisons use different arithmetic.** The Schur complement identity works directly between endpoints where an interpolation might not preserve positivity. The signed suffix test does the opposite, bounding every possible discrete completion by projected support. Try the two-ended test on an unavailable pair with unknown base, then the duplicate-residue argument on the full integer support. The controls are the common-base theorem and the surviving real projected witnesses. These transfers concern the observed inequalities and give no identification of the underlying spaces.

## Register

| ID | Actual outcome | Evidence |
|---|---|---|
| `faces` | Every horizon of at least three returns leaves just the upper interval on the Busy slice for mismatch fee at least one and outside slopes up to four. | [Proof and First control](campaign58_observations.md#three-returns-remove-two-price-ranges) |
| `harmonics` | A common strict exchange permutation must have 64 output parities of degree six. Repriced all 440 signals at 2388 and 258. Both B failures now have strict witnesses at 1128. | [Rank and directed charges](campaign58_observations.md#directed-harmonic-edits) |
| `paths` | Exact six-bit surface throughout protection price at most one half. Three clean and eight spent reveal a strict geometric gap at higher prices. | [Cell certificate and intersecting balls](campaign58_observations.md#six-bit-prices-and-a-placement-obstruction) |
| `digits` | Clean expected numerator 135 at four and eight on B. Inverse degree five achieved at ten. The 25 physical seam tests attain compatible minima 2,4,6 at 625 and supply 72 two-list quartic faces. | [Primary and inverse](campaign58_observations.md#clean-expected-depth-under-a-persistent-cap) · [Sender and legal edits](campaign58_observations.md#three-disclosure-dates-on-two-actual-rings) |
| `rdic` | Any fourteen reliable pairs suffice at known base by a two-point identity. Original-only local gates have degree at most six. | [Conditional positivity and script cut](campaign58_observations.md#singletons-and-reliable-pairs) |
| `union` | A Boolean table prices all joint penalties without endpoint-set families. ABABA minimum name coalitions shrink from three to one under earlier disclosure. | [Two prices and two announcements](campaign58_observations.md#price-changes-at-the-first-retirement) |
| `incidence` | Two transverse questions give exact worst depth floor of half the group size plus four, with the original common lie and urgent payment. | [Adversary and replay](campaign58_observations.md#two-noisy-transverse-tests) |
| `exchange` | The six-row endpoint projection certifies all 28 deletions on each of eight path menus. Full halves all cost four adaptive replies. | [Twin witnesses and both tariffs](campaign58_observations.md#all-graph-holdouts) |
| `transport` | At the reference fees polling has two density breaks at 1/9 and 1/2. Charging only positive signals removes the first. A changed successor guard costs one extra bit at horizon two. | [Limits](campaign58_observations.md#buying-a-poll-before-the-event) · [Ray rights](campaign58_observations.md#radius-tolerance-and-legal-successors) |
| `lifts` | At exhausted unit-star supply a rectangle with a matching is necessary and sufficient. Seven of eight degree slots fail on six sites. | [Prices and private deletions](campaign58_observations.md#a-star-criterion-at-exhausted-supply) |

## Next scope

| ID | Question | Discriminating control |
|---|---|---|
| `faces` | Can a fourth strict interval occur when the number of returns changes the first quote slope? Does the Busy half-line persist for its moving slope? | Use the six three-return maxima, track cumulative starts with positive move prices and include the actual First comparison. |
| `harmonics` | Can the 64 degree-six output parities and the derivative constraints coexist with strict support drops? Determine the next unrestricted B price in 968–1128. | Impose the joint residue constraints on the highest coefficients, compare each tight spectrum and the joint digit map under symmetric and cyclic work. |
| `paths` | Determine the remaining surface above one half and the exact bill for a geometric residual with three clean and eight spent. | Replace abstract seven-leaf splits by actual two-ball intersections. Apply the star matching check to the four spares. |
| `digits` | Settle degree four at ten, the omitted-26 and omitted-89 integer projections, and implicit controller deployment. Do the two-ring minima extend to more radii? | Keep exact count rows, the full 225–623 replay gate and 135 clean. Compare nested policies with literal two-list captures and both costs of a changed seam. |
| `rdic` | Does the two-point proof allow fourteen unknown-base pairs or the old three adaptive and five fixed? What is the sharp local live degree? | Try the missing edge on the unchanged four-set, a moving base and the four-member swap. Verify any higher-order local write on every current list. |
| `union` | Finish the full critical coalition tables for the remaining original stocks and measure the premium for unknown early surcharges. | Use packed bits with the grouped release recursion. Demand a common first receiver on 144 and 640 for names as well as moves. |
| `incidence` | How does arbitrary noisy group count trade against singleton depth? Can independent deadline profiles with positive fees be handled in polynomial time? | Preserve the honest urgent answer and last positive, then try three purchased group cuts and report their code charges. |
| `exchange` | Where does the first withheld graph lack an endpoint twin? Can a cheaper path quotient still certify it? | Preserve the label-sensitive failure, all old folds, both pointer caps and timing controls. Try a genuinely new graph before selecting any address. |
| `transport` | Determine the density law at unequal early fees or outside the current vertex polygon. Is the guard memory premium unbounded? | Keep both fee timings, free choice before the first sale, shifted seams and the original all-ones arithmetic guard. |
| `lifts` | Replace exhaustion by a specified number of unused subsets. Does matching capture multiple active centres? | Start with the failed 6-site star, the successful 7-site rectangle and the three forced early root names. |

## Research omissions and constraints

### Policy restrictions

No policy exclusion was needed for these observation, recovery and fee experiments.

### Interrupted investigations

The two projected integer suffix searches stopped after crossing the stated frontier limit. The earlier real solutions and integer failures on the other projections remain separate evidence. A first implementation of the urgent assay replay mistakenly used the ordinary low act after confirming a spent opponent. The deadline check exposed this, and the proof and replay now use the eligible third act. There is no unreported interrupted host run behind the depth result.

### Mathematical obstacles

The moving-slope interval maximum, arbitrary common permutation, exact next B price, high-protection six-bit surface, compressed controller with implicit transitions, cap-four inverse at ten, sharp local live degree, unknown-base improvement and independent-profile algorithm remain open. The proof at exhausted star supply requires a private witness on every subset. A failure of the rectangle test away from exhaustion settles no general lower bound. The density theorem uses equal early fees within its stated polygon and a fixed high target charge. The formulas and restricted cases above give the evidence for the next tests.

### Technical limitations

The calculations are paced on one core. Hardware timing is retained solely as a previous control. The critical surcharge bit table was evaluated on three stocks, with prices and singleton controls read from the 37-stock ledger. There was no full 34-stock extension on the larger physical populations. The actuator experiment reuses the already checked joint edit population and performs fresh interpolation and correction tests. The 31,680-set observation was a design pilot. The reproducible harmonic panel retains the exact 3,840 square placements and two explicit higher-cost witnesses. Pilot exchange menu design used a prior reconstructed full key array. The fresh runs derive projected keys again from the literal graph paths and the label bound.

### Scope deviations

The successor restriction is a new post-disclosure rule on report letters. It leaves the unchanged arithmetic guard as a control. The interpolation extension studies least decision degree on two rings, not the least degree of an integer interpolant on a long strip. The higher-precision regime and simultaneous menus at four or more undisclosed questions remain to be explored. The digit edit transfer concerns individual corrected decisions and grants no invertibility of a modified complete report. The sparse controller comparison specifies a literal keyed loader. A full recosting of arbitrary update programs and re-running the earlier large suffix exclusions were deferred, so no change to 225–623 is claimed.
