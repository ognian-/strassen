# Campaign LVIII · What must survive until the next announcement?

[Advance questions](fiftyeight/choices.md) · [Geometry of Context](context/README.md) · [Previous chapter](campaign57_choices.md) · [Checks](../test_composition58_choices.py)

## Every minimum color dictionary recovers its graph

[Solver](fiftyeight/choicescover.py) · [Dictionaries, packings and obstruction masks](../artifacts/campaign58/choicescover.json) · [Original game and numbering](campaign57_choices.md#the-price-of-merging-punctured-colorings)

For the three paid graphs, **every** minimum library for the four completions recovers the paid adjacencies. On each admissible nonedge outside the three terminal pairs some chosen coloring makes its endpoints equal, with both present. The optima 36, 30 and 33 admit independent packing certificates and an optimal purchase in two stages. Buy 33, 27 and 30 triangle colorings first, then three more in each case for the free single edges. Each paid coloring stays fixed between announcements.

At each puncture, enumerate the actual legal colorings and form their coverage masks on the old split requests, in [the original order](fiftyseven/choicescalendars.py). A request cannot move to another puncture. Delete masks strictly contained in a larger one when minimizing cardinality. A row is dominated for both stages, since reusing its larger replacement only adds options. Take any uncovered triangle request and try every coloring covering it. Minimize first the number of early purchases, then the total including a cheapest completion on the remaining singleton-edge requests. The archive gives full masks on both sides of the extension, so the chosen offers can be looked up in the physical rows. For the lower bound select requests that never share a mask. Recursing with and without one candidate, and removing its conflicting neighbors when selected, gives a packing with exactly the total size above in every case.

Independently, **before** dominance pruning delete every coloring identifying the two present nonadjacent endpoints in question. If one demand is orphaned, all libraries need such a coloring. Otherwise compute the new optimum at that puncture. All 63, 64 and 63 tested nonedges have an obstruction at some puncture. For graph 0, pairs $(5,9),(6,7)$ already raise the puncture-3 bill from five to six. For graph 2, $(3,12)$ raises the puncture-8 bill from two to three. Every other recorded certificate has an orphaned demand. We stop at the first successful certificate per pair. This does not classify the full set of certifying punctures.

### When a packing works on *every* subpopulation

Apply the same test to the two [paid stock tapes](campaign57_outwalk.md). On a given deadline draw an edge between requests sharing a prefix of individually minimum cost. A request can always buy its own script. If a request and its whole remaining neighborhood occur together in one feasible mask, delete the request and record this mask. **Successful elimination proves cover equals packing for every induced population.** Given a subset, take its first remaining request, buy the recorded mask and remove all it serves. The requests thus taken form a packing since no later chosen request could share a mask with an earlier one. This argument uses a real common prefix for the neighborhood. A clique test alone would be unsound.

The elimination succeeds at all 62 distinct nontrivial cuts on the longer tape and 53 of 54 on the shorter. Between retained cut values the eligible families are unchanged, and after the last date only private offers matter. The sole exception is **date 43 on the shorter tape**. Here 689683, 2278939 and 2672131 are pairwise compatible with no common prefix, giving packing one and cover two. Two clients cannot exhibit this failure. Their separate one-date prices are one message at date 42 and two messages at 43 if the sender knows the client at the outset. Before the request is known no such choice can guarantee every optimum. This last assertion concerns the single common prefix at 43. It does not infer a 42-to-43 branching controller from subset containment.

Returning this stock test to the paid graphs resolves the corresponding **proper-subfamily** problem at every puncture. On representatives 0, 1, 2 respectively, 9, 8, 10 punctures have a triple with pairwise offers and no common coloring. Every other puncture admits the neighborhood elimination proof above. Thus, although the full demand is always tight, precisely **27 of 42** individual punctures admit a packing gap for a smaller set, always already at three requests. For example, on graph 0 punctured at vertex 0 take zero-based request bits 2, 9, 16. The masks in `proper` use one-hot request identifiers. The independent test checks every witnessing pair and absent triple against the original physical colorings before dominance, and checks every elimination step on the same unpruned data.

## Live stock changes which priority comparisons are indispensable

[Exact schedules](fiftyeight/choicesgates.py) · [All 28 records](../artifacts/campaign58/choicesgates.json) · [Hierarchy control](context/driver/hierarchies.md#negative-control-from-actual-binary-gadgets)

For the archived 28 binary mergers, retain each actual triple of factors and its leaf support. One round executes a nonempty disjoint set of currently legal merges. The children remain in stock until all the outputs of the round have destinations. Thus $s$ old items and $j$ simultaneous merges require $s+j$ slots and leave $s-j$. Stop at the stated round or exhaustion. Compare a request for an event to have occurred by then to one for its output still to be present then. Unrequested work is permitted. Priorities order the physically possible events over the entire unrestricted history. Process them greedily, accepting a request exactly when the accumulated acceptances can all be met by some schedule.

To find the **smallest fixed family of pair comparisons**, enumerate orders. Whenever swapping consecutive requests alone changes the selection, their comparison is compulsory, since that is the only changed answer. These comparisons suffice for any deterministic selection rule on permutations. Orders agreeing on them are linear extensions of a common partial order, connected by swapping incomparable neighbors. One can bring the desired next element forward past incomparable elements one at a time. Every such swap preserves the answer by construction. The archive also checks constancy directly on every cell. This is a fixed family of comparisons, with no bound claimed for adaptive questions or encoded messages.

| Cases | One round, one extra slot | One round, two extra | Two rounds, occurred | Two rounds, live |
|---|---:|---:|---:|---:|
| 25 ordinary dependent cases | 1 | 1 | 2 | 1 |
| Cases 24 and 27 | 6 | 3 | 7 | 11 |
| Case 28 | 3 | 2 | 2 | 2 |

Entries count necessary pair comparisons. Two-round columns agree under the two scratch budgets. The [first false union](context/driver/hierarchies.md#negative-control-from-actual-binary-gadgets) remains $abd$ in case 1. Initially $ab,bd$ are available, while their union cannot be merged. After $bd$, the support $bcd$ is available and consumes $bd$ in the second round. The two events coexist in a history, yet are never live together. In case 28, $ac$ and $bd$ can end live together after one round only with two extra slots. Precisely that extra slot removes one forced comparison. In cases 24 and 27 the retention question raises the two-round comparison price despite preserving the minimum final stock of two.

### Which component is a necessary waypoint?

On the [six-edit compiler](campaign57_groups.md) to the first fixed destination at reserves 14, 15, 16, retain all 144, 432, 720 legal orders respectively. Each vertex is a whole executable script. Charge two for a mixed opening pair at date two, zero otherwise. A step interchanges adjacent edits. At every allowed peak and bound on successive failed visits, carry the current run length and minimize total failures, then steps, by nonnegative shortest paths. Enumerate the bounds in increasing order and separately test connectivity without a run limit. Repeat with every other successful component forbidden.

Reserve 14 has no path between components. At both 15 and 16 every pair has the same optimum of three consecutive failures, three total and four swaps. Forbidding the third component changes nothing. Now run the identical test on **all 176 paid orders of 539** after the [third loan](campaign56_thirdloan.md), charging the number of the two measured debts actually outstanding. At date two Aa and Bb require six failed visits and twelve swaps. Only **three** consecutive failures are needed, but removing DC makes the transfer impossible at any duration. The forecast of a higher finite barrier fails. At date four six zero components occur, of sizes 36, 36 and four singletons. From the component represented by `AaBbDCcd` to `BbAaDCcd` the minimum peak is two, with nine failed visits and twenty swaps, still in runs of three. Other successful components are indispensable. This distinction between temporary diagnosis and total time is measurable without changing either endpoint task.

### Paying an adjacent swap on 506

For each of the nine [record-setting scripts](campaign57_scans.md), freeze its selected occurrences, retime fixed calls greedily and try **every** adjacent exchange after the compulsory opening. Every exchange executable for those two actions restores the exact state at the second boundary, as checked against the true stock and debt. Consequently the whole suffix is still legal and the signed ledger is unchanged. For the nine scripts the numbers of such exchanges are 58, 60, 60, 61, 61, 61, 59, 58 and 58. **None** improves the hidden-interval base. On the span-23 witness this preserves the observed 326 total and 139 base against every single adjacent change, even without imposing a span cap.

For the proof use a DAG on boundaries with ordinary cost one and zero cost for an interval returning to its start with no call advance and using at most two axes. A swap at $i,i+1$ changes just boundary $i+1$. Every interval passing strictly across that boundary has the same axes and endpoints. An improvement must pass through the changed boundary as a DAG vertex. Combine the old forward and backward distances with all possible last incoming and first outgoing edges there. This is exact for strict improvement. As a positive control sort the retained occurrences of the span-one witness instead. Of its 60 exchanges, only positions 614–615, occurrences 690 and 691, improve 170 to 163. This explains why two ordered optima with the same base price can have different prices after **one future exchange**. It does not close the unbounded reordering problem.


## The three-substitution mark on a whole tariff ray

[Finite inequalities and four-cell tests](fiftyeight/choicesmark.py) · [Certificate](../artifacts/campaign58/choicesmark.json) · [Anonymous game contract and duel argument](campaign56_latermark.md) · [Earlier substitution](campaign57_choices.md#the-exact-price-of-the-hidden-mark)

For downstream order three, take $(p,u,v,d)=(100,0,10,175+x)$, **all $x\ge0$**. With the earlier shared flags and fresh cells, the maximum loss $H-S$ from hiding the mark on this ray is
\[
  0\quad(i=0),\qquad 8\quad(i=1),\qquad {28i\over i+3}\quad(i\ge2).
\]
Thus the candidate is attained at every order beyond one and there is a prefix exception. These are lower bounds over unrestricted tariffs. The proof of the upper bound below fixes this ray.

Let $h$ be the downstream optimum at mark zero with two flags. On $0<x<28/3$ the efficient menu has the three bills $(h,h+122),(722,722),(806+x,631)$ with $h=694+3x$. The one-flag and no-flag prices are 101 and 92. To check a continuum with integers, each path bill has form $m+kx$ with integral $m$ and $0\le k\le4$. Indeed after four replies naming one row, all competing rows are gone and that same row question is a forbidden self loop. The price recurrence only adds edge costs and takes minima or maxima of resulting affine bills. A comparison can change within the range only at a rational with denominator at most four. The checker uses one interior sample in each of 56 intervals, with the [joint tree recurrence](fiftythree/_serial.py). All comparisons to the proposed bills satisfy the same denominator rule. At breakpoints, the weak ceiling claims continue by constancy of the finite set of strategies and continuity of their costs. For lower exclusion, any simultaneous strict improvement over the proposed boundaries would persist in an adjacent open interval.

A uniform tree costs at most 722 at either mark, however large $d$ becomes. Use pairs until resolution or the first invalid. Without invalid replies seven votes suffice. If the first invalid comes before five valid votes, keep asking pairs through five valid votes unless already done. At five, at most two cells survive, each having occurred at least twice. Their substitution balances sum to at most one. Two simple distinguishing votes therefore suffice, with at most one additional simple invalid if still available. Two paired invalids and five valid pairs leave 18 units for those distinctions. If the first invalid follows six valid pairs only one simple distinction is needed, with at most one repeat. Valid row surcharges are disabled after the first invalid. Monotonicity then fixes $h=722$ beyond $28/3$.

### Upper bound along the ray

Write $A=(2i+1)100$. The [valid-answer lower bound](campaign56_latermark.md#upper-bound-for-every-first-order) gives, with $q=91,e=84+x$,
\[
 S\ge A+h-\max(0,9-i-ix)
\]
because $L\le\max(9,x-7)$. Pairs in the first game and the uniform tree give $H\le A+722$. On the first invalid the downstream allowance falls to 101, ample to pay the possible invalids and continuation out of 722. This also proves $H=S$ beyond the stated breakpoint.

On the varying part the first-pair then simple strategy from the same valid counts gives $H\le A+h+ix$. For mark zero use the bound $25i+p+id=A+ix$. The rival valid excess for $k$ wrong row replies is at most $8-7k-(i-k)d+122-d\le0$ with $1\le k\le i$. Repeating a flagged simple question fits since $18+101<h$, and a second simple flag is paid by the drop from 101 to 92. A flagged initial pair followed by simple questions fits within $p+4+25i+17+9+101$. Consequently
\[
 H-S\le\min(ix,28-3x)+\max(0,9-i-ix).
\]
If the correction is positive this is at most $9-i$, otherwise at most the crossing value. The mark is known at order zero.

### Attainment

At $i=1,x=6$ the full two games give **1010 and 1018**. At $i\ge2$ choose $x=28/(i+3)$. Pairs and the individualized downstream trees give $S=A+h$, since the rival minimum is at most $h$ and the remaining invalid allowances fit. For $2\le i\le8$ restrict the first adversary to valid replies on four cells with first row reply zero. Keep all four surviving substitution balances and use the proposed two-coordinate bill at the surviving cell. The three minimum values over row, column and pair requests are computed separately for each terminal program. Their minimum is $A+722$ in each case. This gives a lower bound against all first-game policies. Full graphs agree at two and three.

At $i\ge9$ a terminal with first bill at least 722 already gives $A+722$ by the same valid-answer bound. Every other terminal pays at least $h$ and $h+122$ on the two marks. Apply the [two-row boundary calculation](campaign56_latermark.md#a-matching-lower-bound-from-two-different-duel-estimates) with $q=91$, $e=84+x$, $t=84$ and $M=25i+100+91i$. Its recurrence uses only the first order and these terminal lower bounds. The duel excess is $(b+1)q+\min(aq+31,be+e-9)$, with $31=122-q$. Here $0<x\le7/3$, so the boundary inequality $e-9\le q$ holds. The resulting total is at least
\[
 h+M+\min(ie,it+31,i+ie-9)=h+A+ix=A+722 .
\]
This proves attainment for all orders. The downstream obstruction at $(20,10,40,28)$ remains intact, with menu $(157,213),(160,160),(185,157)$ and slack three. The new ray does not bound that part of tariff space.

### Buying the supplier signal at an actual node

Apply the old supplier test at ceilings $(457,451)$ in quarter units. Assign AB to acceptance and BC to refusal on [gate 66](campaign56_sharednodes.md), request `107/60/01` at activation reduction 12. This assignment of clients is a new coupling. Only one node may be activated, on a common tree. With no signal the best worst price is 536. With the bit before activation, take trace zero, activating node 1 for AB and node 0 for BC. The actual bills are 524 in both cases. Enumerating all singleton and empty activations on all eligible traces proves optimality. A bit costing $c$ is worth buying precisely for $c<12$. Arrival after activation leaves 536, even if the bit itself is free. The reverse question for the gate is which suppliers can be distinguished before that node. No chiral algebra factorization axiom follows from these scalar experiments.

## Overlapping expiry families

[Recurrences and physical losses](fiftyeight/choicesdelay.py) · [Contacts](../artifacts/campaign58/choicesdelay.json) · [Disjoint comparison](campaign56_expiryflow.md#a-conservation-law)

Retain eleven mandatory versions. On one charged loss, two incident families can expire together in addition to those versions. Each of the $r$ families has $q$ optional versions at a common margin $a\in[0,1]$. At a maximum optional exposure $j$ the largest number $K(j)$ held is
\[
 K_{\rm cycle}(j)=\lfloor rj/2\rfloor,\qquad
 K_{\rm star}(j)=(r-1)\min(j,q)+(j-q)_+,\quad 0\le j\le 2q.
\]
Sum the cycle inequalities and alternate floor and ceiling halves, leaving an additional low site at odd size. On a star minimize the center occupancy after filling each leaf as much as possible. For even cycles the old recurrence applies with capacity $2q$ and clipped margin $\min(1,ra/2)$. In particular the [known dimension](campaign56_expiryflow.md) is $2q-1$ after fixing the clipped total.

### Two offsets suffice for one version per family

Set $q=1$. At step $h$ denote a surcharge at budget $b$ by $X_b$ and its normalized deficit by $D_b=11\min(h,b)+2b-X_b$. The transition is
\[
 X'_b=\min_{0\le j\le2}\{(r-K(j))a+\max(X_b,X_{b-1}+11+j)\},\qquad X'_0=0.
\]
Set $A=\min(1,(r-K(1))a)$ and $B=\min(2,1+A,ra)-A$. The whole curve has form
\[
 D_b=(b-L)_++(b-H)_+,\qquad 0\le L\le H,\quad \lceil L\rceil\le H .
\]
Initially both offsets vanish. **Add $A,B$ respectively**, sort, then if both results are in the same unit interval move them apart at fixed sum until one reaches a boundary.

Indeed for $y_b=D_b-D_{b-1}$ the transported amount is
$\min(y_b,A+(y_b-1)_+,A+B)=\min(y_b,A)+\min((y_b-1)_+,B)$.
This follows directly by substituting the three choices. Beyond the previous horizon the constant tail has $y_b=2$ and the same formula holds by taking the minimum with the new mandatory loss. The two summands act on the two clipped unit slopes in order. For a single ramp, the decrease $\min((b-L)_+,1,A)$ equals the effect of shifting its offset by $A$, and similarly for $H$. Offsets within one interval contribute to integer samples only through their sum. The final adjustment restores the separation condition exactly. The checker compares literal recurrences on all quarter-grid triples for both graphs and $3\le r\le6$.

After fixing the accumulated sum of $A+B$, **one continuous coordinate** suffices. It is necessary on both three-vertex graphs. In twelfths compare margins $(2,4)$ with $(4,2)$. Star offsets after these histories are $(4,14)$ and $(2,16)$, and triangle offsets are $(6,12)$ and $(4,14)$. A common further margin of one twelfth preserves both distinctions. Varying the first margin slightly below four at fixed sum six gives a nonconstant affine interval for the first offset and hence for the first budget. Zero further coordinates cannot recover the price.

The two graphs have different large-budget delays even though both lose at most two family keys. With constant margin $1/12$, first contact on the star occurs at **$12b+4$** nonterminal steps, on the triangle at **$8b+2$**. In twelfths, the star has offsets $(0,12)$ after four steps. Each later step adds $(1,2)$ with no further adjustment. The triangle has $(0,12)$ after four steps. The next six steps first bring $L$ to 12, and two more give $(12,24)$. Integer translation proves the formulas after checking the first two blocks.

### Two classical graph invariants determine every capacity

[General offsets and graph checks](fiftyeight/choicesoffset.py) · [Graph census and derivative tests](../artifacts/campaign58/choicesoffset.json)

In fact the preceding computation extends to **every** finite undirected graph of incident families. Remove isolates first, since all their versions may be held without risk. On the remaining $r$ vertices let $\alpha$ be the independence number and $\alpha_f$ its edge-based linear relaxation, with variables in $[0,1]$ summing to at most one on every edge. Put $m=\min(j,2q-j)$. Then
\[
 K(j)=r(j-q)_++2\lfloor m/2\rfloor\alpha_f+(m\bmod 2)\alpha.
\]

For $j\le q$, each occupancy is at most $j$ since every vertex has a neighbor. At even $j$ scale the linear optimum by $j$. It can be taken half-integral. Indeed on a fractional component of the tight edges one can alternate a small perturbation along a bipartition, contradicting extremality. An odd cycle instead forces all values there to be one half. At odd $j=2s+1$, vertices holding more than $s$ form an independent set. Subtract one at each of them. Every edge now has sum at most $2s$. The upper bound follows, and adding a maximum independent set to an optimal even solution attains it. When $j>q$ one can fill each vertex up to at least $j-q$ without causing any violation. Subtract the common floor and apply the first case. Enumeration on every labelled graph without isolates on four vertices checks the formula through three versions per family.

Thus the odd-budget deviation from linear interpolation on $0,\ldots,q$ is precisely $\alpha_f-\alpha$. This connects the expiry model to the packing questions for color dictionaries and stock. It also distinguishes what those results need. Here the incidence constraints are literally edges. There the three clients at date 43 need a whole-prefix test even when the pair graph is complete.

### Arbitrarily many versions need only a fixed number of offsets

For $p=2q$ define
\[
 c_j=(K(p)-K(p-j))a,\quad A_0=0,\qquad
 A_j=\min(A_{j-1}+1,c_j),\qquad \delta_j=A_j-A_{j-1}.
\]
All increments lie in $[0,1]$. The deficit with $p$ in place of two always has the form
\[
 D_b=\sum_{j=1}^p(b-L_j)_+,\qquad
 0\le L_1\le\cdots\le L_p,\qquad \lceil L_i\rceil\le L_{i+1}.
\]
Start at zero. Add $\delta_j$ to $L_j$ by rank and sort. In each unit cell preserve the sum and leave at most one interior value, pushing the others to its endpoints. This computes the entire new curve. It only uses monotonicity of the capacity function.

To see why, put $y_b=D_b-D_{b-1}$. The three-choice calculation generalizes by replacing its transport with
\[
 T(y)=\min_{0\le j\le p}\{c_j+(y-j)_+\}.
\]
Then $D'_b=D_b-T(y_b)$, including the old tail $y_b=p$. For $k-1\le y\le k$, terms through $k-1$ have minimum $A_{k-1}+y-k+1$ and the remaining terms have minimum $c_k$. Thus $T(y)$ sums $\delta_i$ through $k-1$ and $\min(y-k+1,\delta_k)$ on the last piece. The offset separation forces the contributing unit slopes to be an initial string of ones, at most one proper fraction and then zeros. Hence shifting by the increments realizes precisely this transport. Packing the resulting fractions within one cell changes no integer sample.

For block count $h$, offsets are at most $h$. Each is recovered continuously as $\sum_{b=1}^{h}(1-\mathrm{clip}_{[0,1]}(y_b-j+1))$ for its index $j$. The sum of offsets advances by $A_p$. Given the block count and the accumulated sum, **$p-1$ continuous coordinates suffice**. This does not assume that optional losses are independent.

For each fixed $q$ the bound is sharp even on sufficiently large **odd** cycles. In the disjoint problem take the [full-rank finite affine piece](campaign56_expiryflow.md) of rank $p$, including the further small positive read. Scale each of those fees $b$ to $2b/r$ on the odd cycle. The new $c_j$ is $(j+(j\bmod 2)/r)b$, approaching $jb$. Every sample in the finite calculation is a minimum and maximum of finitely many affine forms whose coefficients converge. Choose an interior parameter vector in the old piece avoiding accidental equalities of distinct limiting forms. The remaining ties involve identical affine forms and therefore identical limiting slopes. Every selected derivative row on a sufficiently small new open piece tends to the corresponding original row. A nonzero rank-$p$ minor remains nonzero, including after the common further read. The tail row records the accumulated sum. Holding that sum fixed on a local affine section leaves $p-1$ independent directions, and continuous injectivity requires at least that many coordinates. This is an existence argument for each $q$, with no explicit threshold for $r$.

At $q=2$ on the three-vertex star, exact finite data already force three continuous coordinates after total. Take fees $(152,195,302,189,263,177,134,99,36,416,280,401)/997$ in order. The offset numerators are $(1806,2788,5185,6085)$. Differentiate the literal price recursion
\[
D'_b=\max_j\{\min(D_b,D_{b-1}+j)-c_j\}
\]
on the selected affine piece. At budgets $2,3,6,7$ and zero-based fee columns $0,2,4,9$, the four rows are $(0,0,-1,-1),(0,-2,-2,-2),(0,-2,-2,-4),(-6,-6,-6,-6)$. They are independent. The checker rejects ties between winning forms with distinct gradients, and obtains precisely the same rows after a further $1/997$ read. On the triangle the same 240-trial search budget found no full-rank witness.

### Two versions on every odd cycle

A different search resolves that failure. First forget a common integer shift of the offsets. In the triangle game search on the seventh grid, ending when all four offsets are nonintegral. Such a chamber can carry four independent directions, while sharing a cell would lose at least one. At the 171st distinct state the offsets modulo that shift are $(6,10,16,22)/7$. Perturb the resulting historical prices slightly with denominator 997 to remove accidental ties. The resulting history proves **three continuous coordinates necessary after fixing total on every odd cycle**, including the triangle.

For odd $r\ge3$ take the fourteen fees
\[
 {3\over997r}(430,564,425,574,278,567,570,140,284,287,141,571,283,140).
\]
Also try one more read at $1/(997r)$. Put $h=(r+1)/2$. At budgets 7 through 10 and zero-based columns $0,10,12,13$ the negative derivative rows both before and after the read are
\[
 (0,e,h,h),\quad (0,h,r,r),\quad (0,h,r,r+h),\quad (2r,2r,2r,2r),
 \qquad e=2\ \text{if }r=3,\quad e=0\ \text{otherwise}.
\]
Subtract the second row from the third. The remaining two-by-two determinant is $er-h^2$, nonzero in both cases. The final row carries the total.

For reproducibility the [checker](fiftyeight/choicesoffset.py) evaluates the displayed maximum and minimum for all odd sizes through 105, rejecting ambiguous winning gradients. For $r=107+2k$ and $k\ge0$, use integer units $1/(997r)$ and carry each value as its constant and slope in $k$. Each price coefficient is $\lceil rj/2\rceil$ with slope $j$. For any selected maximum require it to dominate every competitor in both constant and slope, reversing the comparisons for a minimum. Ties in the constant must agree in the slope and entire gradient label. Label a selected term's fee derivative by its index $j$, meaning negative derivative $\lceil rj/2\rceil$, and carry the labels of inherited terms. This certifies the four rows for the unbounded tail by a single set of affine comparisons. These sizes count vertices in the abstract cycle. There is no assertion of a physical board for every size.

### Returning to actual ancestors

The four original three-spare representatives contain 6400, 6408 and either 9468 or 17660. In a valid filled state remove two optional keys together. Losing 6400 with the third loses **three** valid versions on every representative, while either other pair loses two. The mandatory keys are unaffected. This is the first physical failure of the independent triangle assumption. These imposed double losses test the old ancestor closure. They do not replace the original root-loss tariff or realize the entire new loss model on those boards.


## Sequential payments and actual double openings on 538

[Physical checker](fiftyeight/choicesdebt.py) · [Native traversal](fiftyeight/_choicesdebt.cpp) · [Graph totals, pairs and replay](../artifacts/campaign58/choicesdebt.json) · [Distinct-term lower bound](campaign57_onechoice.md)

Use all 310 old auxiliary labels and all 320 labels involving exactly one term outside the 129-term set $S$. A label records an operand pair. Require every prefix to have at most one **exterior label with nonzero signed balance**. Opposite signs of the same label can pay in either order. The label may be replaced as often as desired after payment. Permit arbitrary balances on the old labels along the way and require zero final balance everywhere.

**The exact minimum is still 65.** The previous theorem allowed a single exterior term over the whole word, even with multiple unsettled labels on that term. The new theorem permits arbitrary successive terms and controls simultaneous signed liabilities. These restrictions are incomparable.

### Exclusion and construction

Retain the original fixed calls, inventory, multiset of outstanding physical loans, compulsory first move and automatic advances. Add one signed register for the label and its multiplicity. For magnitude $m\ge1$ encode the absolute value as $1024(m-1)+i$ with $311\le i\le630$. Expand every physically permitted opening and repayment on the above alphabet, checking the register before accepting an arc. Include the compulsory opening in the count. The complete search from the initial state reaches 119,187 vertices and 437,588 arcs.

Apply [the earlier integer filter](campaign57_onechoice.md#lower-certificate) to 128 actions. First prune overlength arcs and labels whose opposite has disappeared. Then charge $2-\sigma z_i$ per action of sign $\sigma$, with the old scale-two input tariffs from [the board](fiftyseven/_outstock.py) except for two old prices. Set $z_{142}=-5$ on $(772635,2871579)$ and $z_{259}=-8$ on $(2199353,2953017)$. A terminally balanced walk pays twice its length. The 128-pass distance bound rises from 228 on the original trial to 248 on the new tariffs, leaving 7,231 vertices incident on the surviving complete walks and 25,495 arcs in the final filter.

At depth allowances 70 forward and 58 backward retain shortest representatives keyed by physical state with register, excess price over twice length and one additive residue modulo $2^{64}$. On an actual balanced word there must be a common state with complementary excesses and residues. A shorter representative can only help the length bound. Collisions can create false candidates. The two sides contain 304,252 and 452,388 records with **zero** candidate matches. This excludes every balanced word of at most 64 joins under the restriction. The old 65-join word gives the upper bound.

For an opposite control splice in **all 64** [attainable closed demonstrations](campaign57_outwalk.md) at their individual slots in that same program. Each outward route uses an exterior label only for its last step. Its exact reverse restores the full physical state. The resulting 374-join word passes the physical replay and the global signed ledger, peaking at 31 stored terms and two physical debts. Selecting any subcollection preserves feasibility. In particular all 2,016 unordered pairs of those clients can be served serially by separate closed demonstrations.

### Opening a second physical loan

Before pruning by price, examine every reached prefix with an exterior result $x$ still owed. Distinguish a result in the debt multiset from a term present in the inventory. Test **every** permitted join opening another exterior result $y$, lifting the register and alphabet restriction for that next move. There are 41 first results, 1,218 incidences and **150 ordered pairs** or 91 unordered pairs. No such opening repeats $x$. The first pair can be reached after 38 actions including the opening, with $(x,y)=(214547,1033747)$.

To test payment, start again from the actual internal slots of the 65-join program. Traverse just the arcs that reverse immediately to the same physical state and register with the opposite label. This reaches 33,497 vertices and 37 first results. For each second opening require a literal inverse without an automatic advance, then retrace the path to the slot. This gives balanced completions for **55 ordered pairs**, 35 unordered. The displayed pair requires just four extra joins by this method. The remaining 95 lack a witness of this reversible form. No exclusion for general repayments follows from their absence.

The checker reconstructs each of the 55 full walks in the original Python interpreter, validates both results outstanding at the indicated date, the signed balance on return and the original terminal state. Eight visits need three outstanding physical loans including old loans. The others need two. A second result in **14** of the pairs could never be the sole exterior result on such a reversible trip from any internal slot. The joint task changes feasibility. For the other 41 compare minimal extra joins for a simultaneous demonstration to two separate visits, always requiring physical debts and immediate reversibility as above. The joint trip costs less on 20 ordered pairs, the same on two and more on 19. At slot 37, taking $(656953,2819641)$ together costs 23 extra joins, saving 18. Taking $(2557497,427577)$ together costs 39, a premium of 24. The 64 closed demonstrations used earlier test a label occurrence and need not leave that exterior result physically owed.

I also tried retaining, for one exterior term at a time, two sums instead of a single signed pair. They are the signed counts as result and as argument. Several different pair balances involving that term may be outstanding. Switch terms only when both sums vanish. This projects every walk with no overlap between terms' unsettled signed pairs. The graph reached 500,000 vertices and 2,213,023 arcs before expanding vertex 467,833. The run stopped at the vertex budget and yields no exclusion.

A physical loan can be repaid through a different operand pair, leaving a signed obligation. The theorem does not settle a constraint on the physical loan count alone. The alphabet also omits moves touching two exterior terms at once except in the explicit second-opening test. The [unrestricted range](campaign56_ledgercut.md) stays 31–65, with 63 open. The insertion interval 44–102, reordering interval 118–157 and deletion price 206 retain their distinct meanings.

## Overwrites in dispatch

[Alert intervals and scripts](fiftyeight/choicesrepair.py) · [Measured profiles](../artifacts/campaign58/choicesrepair.json) · [Release barrier](campaign57_choices.md#no-longer-dispatch-route-beats-35)

Let an enabled address inherit its next immediate alert backwards through an uninterrupted enabled interval. On each script split the inherited extra load into the maximal immediately unneeded gaps $[x,y)$ ending at a required date $y$. One overwrite can clear the inherited alert for that gap by resetting just before the required date. It costs one separate instruction, with state loads still measured at the original dates. Alternatively use a common lookahead $h$ and keep just the last $\min(h,y-x)$ dates of every gap. The scripts use the original signed diagnostic, with the initial and final dates counted.

On the first 58-edit script at 1,016, 30 gaps raise the cumulative load from 1,316 to 1,707. Lookahead through 14 keeps peak 30. At 15 it becomes 32 and at 16 it reaches 35. With one through five optimally placed overwrites the minimum sums are 1,687, 1,668, 1,649, 1,630 and 1,612. Remove the longest gaps first, since savings add without interactions. For a required peak, instead scan the dates and whenever capacity is exceeded remove enough active gaps with latest end dates. Any solution matching the greedy choices so far must delete at least that many currently active gaps. Exchange its choices for the later-ending ones. The past remains covered by earlier greedy choices and future coverage can only increase. This proves minimum overwrite count at each peak. The two objectives are optimized separately.

The global minimum instruction count for peak $30\le k\le35$ at 1,016 is
\[
  58+(35-k).
\]
The [two-triple argument](campaign57_choices.md#no-longer-dispatch-route-beats-35) forces 30 immediate addresses together with five others persisting to the first $F$ release after the last $B$. Each overwrite can remove at most one of those five at this date. Every transfer still takes at least 58 original edits and needs immediate peak 30. The scan on a 58-edit witness attains every bound. For a charged reset of price $p$ replace the surcharge by $p(35-k)$ for nonnegative $p$. This proves a length versus peak frontier. The cumulative optima above concern fixed scripts.

At 1,017 there are already ten eligible filled triples on the support names. At 1,024 both measured scripts have zero guards. At 1,021 the independent 79-edit $2\to3$ prefix control still has zero guards. These statements do not extrapolate a six-address obstruction across release planes. In the compiler a reset paid at a failed read also splits a run. At the two-date opening of 539 the indispensable DC component acts as a natural separation between two runs of length three. A paid reset without a physical path through DC cannot restore connectivity.

### Detours versus an overwrite

There is a stronger reduction for cumulative costs on *all* routes at 1,016. With infinite lookahead, when an overwrite costs at most two instructions, a shortest 58-edit physical route plus selected overwrites weakly dominates any given route with overwrites, in both instruction cost and cumulative load. It also weakly improves peak. Thus the remaining cumulative optimization may be confined to shortest physical routes. In the immediate variant the global minimum is **1,316**, even with arbitrary detours.

Write $X,Z$ for the original and desired installed sets and $B,F$ for the two compulsory release triples. Consider three disjoint pieces of the route.

1. From $X$ to the first $B$ release keep just the last removal of every bit belonging to $X$ outside $B$.
2. After the last $B$ before the first $F$, and until that $F$, the installed set is $B\cup F$. Retain the first addition of each incoming bit and the last removal of each outgoing one. The common bits can stay on.
3. After the final release, necessarily through $F$ into $Z$, keep just the first addition of each bit belonging to $Z$ outside $F$.

Join these subsequences by the two actual arm changes of the 58-edit route. At the two retained release dates use the original states just after the selected releases into the bridge and into $Z$. At each retained bit edit sample the original just after that edit. Include the initial state. These samples are in order. The new state at each date contains the sampled active set, since a retained addition is first in its piece and a retained removal is last. Every newly enabled identification only coarsens the observed partition. Thus feasibility persists. An address critical in the larger state must have been on and critical in the smaller one. Otherwise deleting it from the larger state still contains a feasible state. This proves immediate domination and transfers the [minimum among shortest routes](campaign57_choices.md#no-longer-dispatch-route-beats-35).

For persistence, every retained address has just one active interval in the projected route, starting either on initially or at a retained activation, and ending either on at the finish or at a retained deactivation. Spend an overwrite on a projected gap if carrying it would guard a sampled date at which the original route did not guard this address. There must be a reason before its next projected requirement, which was also an original requirement. Either there was an original overwrite, or the bit went off and back on. In the latter case both toggles are omitted edits. Indeed the original was on at the start of the projected active interval and at every projected requirement. Charge the first gap from that start and any later gap from its preceding requirement. These spans are disjoint for that address up to required endpoints. Different addresses cannot share a toggle. Every new overwrite therefore replaces either a distinct old overwrite or two distinct omitted edits. No retained load increases. This proves the claimed reduction without assuming any particular ordering of neutral bits. Under finite positive lookahead, shortening the time between retained dates can itself change a warning. That case needs a further argument.

## Unequal service menus on the same Walsh list

[Complete lower envelope](fiftyeight/choiceswalsh.py) · [Lists and prices](../artifacts/campaign58/choiceswalsh.json) · [One-use games](campaign55_stalerows.md) · [Truthful minima](campaign57_choices.md#why-these-are-exact)

Serve two arbitrary physical words in order. Install the same list of $n$ OR addresses at both dates. Pay $2np$ total for refreshes at fee $p>0$. At date one only the public address $j$ can be stale. At date two allow damage at $j$ **and** at any one new address. A stale posting may happen to be correct. The exposure error budget is shared with the raw questions. The reset control restores one error at each date.

The exact price is the least of $r+2np$ over the following supporting points $(n,r)$. Under resets add one to every $r$. Breakpoints are listed in order of decreasing fee. Intermediate budgets can tie at crossings.

| Objective | Writes | Supporting points | Breakpoints |
|---|---|---|---|
| Exact | Verified | (0,19), (1,15), (4,9) | 2, 1 |
| Exact | Exposed | (0,19), (3,13), (8,9) | 1, 2/5 |
| Unit loss | Verified | (0,7), (2,5) | 1/2 |
| Unit loss | Exposed | (0,7), (4,5) | 1/4 |

For the lower bound first force a long honest service, or a full one under reset. Allow nature to answer all refreshes outside $j$ honestly at the first date. At the second date restrict damage to a single stale address anywhere. This subgame is always available, whatever the first transcript. Enumerate all lists with up to one verified or three exposed copies of each address. These caps lose nothing since a triple certifies the bit and disagreement certifies the spent error. Use each list's *own* first and second worst costs in the [raw game](campaign55_stalerows.md#verification), with honest-path charges on the first when appropriate. Taking the lower convex envelope gives the table for each $j$ separately.

For attainment keep the first service's honest and robust depths jointly. A first path strictly longer than its honest maximum certifies the spent error. In that case the second service can use the honest policy. On shorter paths it can continue to protect against a lie.

* With no writes the singleton exact first game takes at most 8 honest and 9 robust questions. Ignore the second posting. Direct replay of [the physical tree](campaign54_walsh.md) takes at most 10 honest and 11 robust, with six sufficient if the error was spent. At unit loss use the intact half at date one for 2 and 3. At date two check placement bits 0 and 2 twice each, breaking disagreement by a third question, for 4 and 5.
* A verified refresh of $j$ makes the first exact depths 4 and 5. Continue to ignore the second posting.
* For three exposed slots double $j$ and add one address in the other half. Ignore the extra slot for the first service, again attaining 4 and 5. On agreement at $j$ the second posting now has at most one error among the other three. The [triple game](campaign55_stalerows.md) with one refresh in the opposite half costs nine. On disagreement the lie is spent. Read both source bits of $j$ and use the six honest questions.
* With the largest lists use every OR for exact service and an intact half for unit loss. The [duplicate policy](campaign56_refreshlist.md#attainment-with-a-damaged-posting) needs 4 and 5 or 2 and 3 respectively. Disagreement in one exposed pair identifies the only uncertain refreshed OR. Two now honest raw questions certify it. The largest lists therefore certify the refreshed values after raw service at these same prices. Before any raw question the [three-copy obstruction](campaign57_choices.md#what-must-be-durable) persists.

### Certifying the refreshed ORs changes the entire exposed tariff

[Additional raw game](fiftyeight/choicespost.py) · [240 roots and eight limiting trees](../artifacts/campaign58/choicespost.json)

Require, in addition to the service, correct OR values at all refreshed addresses **by the end of each service**. Truthful verified writes make this obligation free. For exposed writes and exact service the new supporting points are
\[
 (0,19),\quad(2,15),\quad(8,9).
\]
The crossings are $1$ and $1/2$. Unit loss retains its two service points. If certification is required **before** raw questions instead, take the verified table with three times the slot counts. All reset variants still add one. At exposure fee $1/2$ the three exact total prices are therefore **16, 17, 18** in order of increasing certification strength.

To prove this it suffices to revisit three exposed slots. Indeed rounding up the previous service lower envelope at all other integer counts gives at least the two new segments. Two copies of $j$ achieve 15. At date two, agreement certifies $j$ and one can ignore the posting for the 11-question service. Disagreement means two honest reads suffice to recover $j$ and six more for the decision. At date one this list has honest and robust depths 4 and 5.

With three slots, placing at most one at $j$ requires at least six honest questions at date one and nine robust at date two. Placing all three there still leaves the entire triple of possible stale outsiders and costs at least $4+11$. With two at $j$ and one at an outsider $k$, give the sender the true $j$ and keep its refreshes honest. The old one-use solver already requires eleven questions for $k$ in the same half. In the other half make the terminal decision record both the exact action and the true bit at $k$. Each word therefore has one of four labels. A wrong exposed return at $k$ spends the lie, so the honest subset of the root consists exactly of the words agreeing with that return. Apply the whole-intersection recursion to every such root with the usual twelve raw coordinates.

For **each** of the eight ordered cross-half pairs, post the two bits $j$ and $k\mathbin{\mathrm{xor}}1$, and return zero at $k$. The resulting 120-word game rejects both nine and ten and attains eleven. All remaining tested transcripts attain at most nine. The upper trees are checked against 119,424 word and error-position cases including repeated honest continuations after early termination. The check stores all root summaries and one limiting tree per pair. This proves at least $4+11$ once more. Under reset the first lower bill increases by one throughout.

For certification ahead of raw reads, any chosen address can be the sole stale entry at date two. The weight-two and weight-three extension pair agrees everywhere else, so fewer than three exposed copies are inadequate even with other slots present. Force all refreshes honest to recover the verified lower bound at one third the slot budget. Majority implements the matching upper bound. These frontiers concern refreshing the chosen list on each of two successive fresh words. They do not address unknown cumulative damage on a third.

## A criterion for bills inside a calendar

[Closure and controls](fiftyeight/choiceswindows.py) · [Certificates](../artifacts/campaign58/choiceswindows.json) · [Earlier sufficient condition](campaign57_choices.md#paying-an-intermediate-calendar)

Fix an arbitrary finite precedence graph, jobs at distinct positions, and any family of contiguous displacement windows with uniform radius per window. Require both endpoints legal. Put one price $c(y)$ on the assignment at a designated interior date and zero elsewhere. Ask whether **all** windows, lengths, endpoint pairs and caps have the same feasibility when every intermediate date must satisfy precedence as when only endpoints do. The following finite criterion handles even nonadditive prices.

For every permutation $y$ construct an antichain $\mathcal F_y$ of sets of legal permutations. Put $\{y\}$ into the family of each legal $y$. For a window relation $W$ and $A\in\mathcal F_y$, send $W(A)\cap\mathrm{Legal}$ into $\mathcal F_z$ for every $z\in W(y)$. Keep inclusion-minimal sets and iterate to stability. Then the answer is yes precisely when
\[
 c(y)\ \ge\ \max_{A,B\in\mathcal F_y}\ \min_{z\in A\cap B} c(z)
\]
for each reached illegal $y$, with an empty intersection costing infinity.

In fact every generated cell has a literal history. Its marked assignment is reachable with no intermediate precedence checks, and its set is exactly the legal reach from the same endpoint by the same windows. Dropping supersets is sound since the legal update is monotone. Finiteness and induction on word length now give every minimal cell. Each window is symmetric, so reverse the suffix to obtain the second set. An illegal assignment of price within cap has a legal replacement if the displayed test passes. Conversely a failed test supplies two actual words. Append the reverse of the second to the first and set the cap to $c(y)$. At the middle date every legal history is too expensive. If a fixed starting order is compulsory, initialize only that order in the forward family. Use the full family backwards.

This goes beyond comparable-pair Monge inequalities. On a three-job chain assign each successive job the prices $(0,2,1),(2,0,1),(1,1,0)$. The first two rows violate Monge at columns 1 and 2 (indices start at zero). The only legal order has cost zero and can stay fixed through every window. On the graph with just $0<2$, charging only job 2 for occupying position 2 fails the criterion. It is the same obstruction as in the actual 58-before-68 calendar. The checker replays that deadline and both sides of the noncontiguous 43/46 control. The finite criterion prices one middle date. The earlier comparable-pair inequality remains sufficient for simultaneous prices at many dates.

### Three words already force an adaptive gap

In the [old census](campaign55_windoworder.md) keep the literal comparison on the original instance, independent of the public subpopulation of fourteen-bit measurement words. One may place that comparison anywhere among adaptive interval counts. The control allows one arbitrary binary partition of the three rules. Both protocols receive the total free. Intervals below are half open and zero based.

The first instance in census order for the following restricted test is **162**, with windows $(65,67,2)$ and $(65,69,2)$. The rules in order are simultaneous, forward, reverse. Condition on just three words of weight five, listed with the decision bits packed over all sixteen public flags.

| Word | Simultaneous | Forward | Reverse |
|---:|---:|---:|---:|
| 569 | 5 | 1365 | 85 |
| 313 | 5 | 1365 | 5 |
| 570 | 0 | 85 | 85 |

A free partition isolates reverse. For the other two rules ask $[0,1)$, and for reverse ask $[0,9)$. The only literal nonconstant masks on the old instance are 2 and 6. Either leaves reverse together with a rule having the incompatible other partition. All 105 intervals have at most two answers here. Asking one count before comparing cannot help, since two words must still agree on that count and disagree on a rule. The two displayed counts jointly suffice. Thus the exact prices are **one versus two**. With at most two words any differing bit suffices for all rules at once, so the population is smallest possible.

The earlier-code exclusion uses a center word and two independent single transfers of an occupied position to a vacant one. Require every interval to be binary and the distinguishing rule's singleton partition to be missing from the literal masks. To test a transfer, intersect the occupied-vacant bitset with the union of the sixteen shifted exclusive differences of each decision channel. Look for one transfer changing only the missing rule and one changing both others without changing it. Both changes are necessary, since a constant rule or identical partitions give a literal solution in one count on these triangles. The two transfers' prefix differences from the center are signed indicators of intervals. With equal signs binary answers on all intervals require containment of the shorter indicator support in the longer. With opposite signs they require disjoint supports. These conditions suffice as well, by subtracting any two prefix vectors. The archive checks all earlier distinct-rule triples by this test, then checks the witness directly from the payment clauses. This leaves the first gap for unrestricted public supports or the entire fourteen-bit domain open. The previous [five versus four](campaign57_choices.md#adaptive-intervals-and-an-intermediate-capacity) control operates on a larger population.

In the compiler the same middle-date question asks which failed orders can be traversed between successful endpoints. Removing DC on 539 deletes an entire legal intermediate choice. Charging solely at the endpoints would miss the disconnection even with unlimited swaps. A test to transfer back is to price a single contiguous calendar step on each side of the DC read instead of allowing an arbitrary number of adjacent swaps.

## Comparisons with shorter names

[Deadline solver and calendars](fiftyeight/choicesheader.py) · [Native game](fiftyeight/_choicesheader.cpp) · [Books and edges](../artifacts/campaign58/choicesheader.json) · [Physical price table](campaign56_firstfour.md#derivation-from-the-physical-prices)

### One mark and an adjacency bit per triple

Fix two fourfold names at their actual positions. Permit **any number of pairs and triples** outside them. Keep the eligibility bit at each remaining date, marking nonfinal occurrences as openings. For each triple additionally mark its first date and whether the very next physical date belongs to that same name. This determines **every adjacent pair's best savings** at both three and four writes. In particular it recovers the optimal date sets. No other matching is needed for these targets.

At three writes score both distributions of one and two writes. An ordinary outside opening has single and double savings 190 and 380. A marked opening has 402 and 804. The only possible within-triple two-date effect is known from the adjacency bit. At four writes add the largest unused single marginal. If the chosen pair touches a short name, at least one unused long first date gives 614. The largest extra marginal from a short name is at most 601, even on a triple with its second date already doubled, since $981-380=601$. On a doubled first date it is $1236-804=432$. Thus an unmarked triple remnant cannot win. When the pair touches only long names every short date is unused and its single price is known. The conclusion depends on the two long first dates and the price table. It gives no answer for five writes.

### Which edges survive?

Delete the marked first dates. In the remaining outside subsequence the openings and closings must form a balanced parenthesis word. An affirmative adjacency bit pins its next physical position as an opening and assigns that opening to the corresponding mark. Every other mark needs a distinct unassigned opening at least two physical positions later. Reject invalid or repeated pins. On the remaining openings check that every suffix offers enough positions for all marks whose lower bounds fall in that suffix. This is sufficient by assigning marks in descending order of lower bound. Pair all openings with their closes by ordinary parenthesis matching. Each mark and its assigned pair now constitute an actual triple. Unassigned pairs remain ordinary pairs.

With these marks and bits fixed, swap an adjacent close and open in the **unpinned** subsequence whenever the new word still satisfies the two tests. These are exactly the valid projected edges. The graph is connected. Each test is a lower or upper bound on the number of unpinned openings in a prefix, since the total is fixed. Two permitted opening lists have a permitted coordinatewise minimum, whose prefix counts are the maxima of their two counts. To move to that minimum, slide each opening earlier, leftmost first. The strict order is preserved and all prefix counts stay between the two bounds. In particular any change of the requested response occurs on a single projected edge somewhere. Realization is per endpoint and does not require the same matching on both sides.

On ten frozen arrangements of the long dates, the panel uses all 105 outside words on a triple and two pairs, up to renaming the pairs. It checks constancy on every proposed cell and equality of the physical projected set with the ballot test, including the pins. Across the ten supports 40 of 241 projected adjacency edges change the optimal price or date response at three writes, and 40 at four.

Two controls show why both markings matter. Switching 023422130101401 to 032422130101401 keeps eligibility and the negative adjacency bit. Moving the first triple date changes savings from 1,630 to 1,418 and from 2,597 to 2,385. Switching 223420314010101 to 232420314010101 instead keeps the first mark and changes its adjacency bit. At three writes the optimum moves from date 1 to 10, but at four writes both still save 2,342 on date 10. Inserting more short names to separate the two long second dates gives 2234562031405160101 versus 2324562031405160101, where the adjacency bit also changes the four-write optimum. The bit is only forced relative to the other stated observations. It need not be purchased when logically determined by the calendar.

### Protected lengths and proper subsets

On the exposed two-bit header **the installed 4,2,2 bill falls from 19 to at most 17** by changing the interrogation. Here as [before](campaign57_choices.md#exposed-stop-prices-on-the-two-larger-trees), quote private depth plus payload and add $b\lambda$ for $b$ exposed header bits. The new tree also works unchanged at $b>2$ by ignoring the added header bits. Its 2,139 nodes are archived with all words. If a transcript could be truthful, send a protected seven-bit word addressed by 00. Otherwise send an unprotected four-bit word addressed by 11. Truthful depth is at most ten and spent-only depth is at most thirteen. The replay covers all 210 clients, every possible single wrong reply and every single header or payload flip, for 3,907 receptions. It checks the stopping boundary before reading any payload bit. The header-plus-payload read then always admits the announced physical decision on the original acceptance sets.

The solver retains the possible clients $X$ and their subset $U$ consistent without any lie. For a question side $B$ pass to $((X\cap B)\cup U,U\cap B)$. Constant questions on $X$ may be skipped since the common true answer leaves both sets unchanged. With $t$ truthful questions left a common decision on $X$ is sufficient, and required at zero if $U$ is nonempty. Once $U$ empties spend the remaining $t+3$ in an ordinary noiseless game. Payments then use the shorter payload. At 3,3,2 the same construction tests six-bit protection and a three-bit spent word.

For a lower test exempt a proper subset of actions. Ignore all deadlines as soon as every remaining honest client could accept an exempt action. This relaxation must pass if each *other* action is required to meet the stated truthful deadline. In either version prune small horizons using the ordinary noiseless problem on $U$ at $t-1$, with the same exemptions. Indeed immediately before the final question all then-honest clients stay possible after either answer. If any tracked honest client is still present, its true answer must yield an action common to all these clients. Thus one may end the noiseless test before asking that question. A noiseless leaf needing $k$ individually forced tracked actions needs at least $k$ ordinary leaves in any refinement. Both tests retain clients and whole acceptable sets, including multiple accepting decisions. The corresponding Walsh test instead changes which actions count as equivalent by recording the extra refreshed bit.

For 4,2,2 it remains impossible to finish by **eight** even exempting action $(1,3)$. For 3,3,2 exempting $(1,1)$ allows the relaxed depth **nine** despite the previous failure on the full set. This pass alone gives no tree under the actual spent deadlines. On both shapes full truthful-only trials one level higher and joint trials at 16 reached their bounds on calls or memo entries. In the first search order the 3,3,2 trial at 17 also stopped. The value $-1$ in the archive means such an interruption. Neither these interruptions nor the relaxed pass support a claim of optimality.

### How much of the old interrogation can stay?

[Replacement trees](fiftyeight/choicesprefix.py) · [Completed trials, stops and replays](../artifacts/campaign58/choicesprefix.json)

Fix a depth $d$. Keep the installed first $d$ questions on every truthful path. After a response that has ruled out honesty one can immediately replace the rest. The prices below are **exact under this restriction**, including all permitted choices of codebook at exposed header width two.

| Shape | Unresolved range | Exactly 17 | Exactly 18 | Exactly 19 |
|---|---|---|---|---|
| 4,2,2 | $0\le d\le2$, price 16–17 | 3 through 5 | 6 through 9 | 10 and up |
| 3,3,2 | $0\le d\le4$, price 16–17 | 5 through 7 | 8 and up | none |

Every truthful path must share a protected length. Two protected header words would require six addresses among four. All 14 or 6 distinct labels are forced by actual singleton clients, requiring lengths at least seven or six respectively by disjoint radius-one payload balls. This gives a truthful deadline for each candidate bill even if every spent-only path gets arbitrary time. For a lower bound follow each forced prefix branch and reject if that relaxed game fails at any one boundary. The first failing bills are 16, 17, 18 at depths 3, 6, 10 on 4,2,2 and 16, 17 at depths 5, 8 on 3,3,2. On 4,2,2 the very first all-zero branch of length three already fails the price 16 test. These are witnesses on real answer paths. They are stronger than failing to build a particular continuation code.

Conversely, test all boundary subproblems under the actual spent deadlines and join the answers on success. At 4,2,2 depth five, 31 subproblems suffice for a tree of 2,179 nodes at 17. Depth nine admits a 2,505-node tree at 18. At 3,3,2 depth seven the 123 subproblems give 3,549 nodes at **17**, reducing the earlier installed 18. Use the old trees unchanged at the high ends. Monotonicity in $d$ fills the other entries, including the 3,3,2 cost-17 trial stopped at depth five. This is a case where **adding more constraints settled an easier open case**. The previously proved unrestricted truthful lower bounds of nine and ten give the remaining 16–17 brackets. No arbitrary-prefix obstruction is claimed within those brackets.

## Reusing an angular preview

[Held measurements](../artifacts/campaign58/choicesreuse.json) · [Protocol](fiftyeight/choicesreuse.py) · [Tree calculation](fiftyeight/_choicessector.cpp) · [Previous exposures](campaign57_choices.md#a-paid-preview-before-choosing-the-angular-instrument)

### A direct calculation on the clade hierarchy

Use the original graph of sixteen binary coordinates modulo simultaneous complement. An edge toggles a labelled clade if all its coordinates agree. Retain the two exchanged labels, the first common leaf and the selected fourth label. At each minimum store sixteen Boolean values. For each subset of the four distinguished labels, record whether some minimizer avoids that subset. Combine by conjunction along a join or concatenation and disjunction across equal-price alternatives. The empty subset stays feasible. The least size of a blocking subset, or zero when even all four can be avoided, is the [original measurement](fiftyfour/sectors.cpp).

There is an exact shortcut for a complete clade tree. Below a node the graph is a Cartesian product of its two child graphs, with **one extra edge** between the all-zero and all-one corners. An optimum path uses that edge at most once. Compute the two corner distances and the three single-terminal distances bottom up. For any multi-source distance transform, first take the two child transforms. Then compare staying with the result, traversing the new edge from the zero corner, or traversing it from the one corner. A corner suffix may use its own completed table. A repeated traversal cannot improve or tie, since it is a positive loop. Cartesian factors contribute independent additive costs and conjoined avoidance bits. This proves the transform for arbitrary starting costs here, including all ties.

At the root there is no extra edge. Work in the quotient by fixing one bit of the opposite child during each child pass and changing representatives by complement between passes. A singleton distance takes the minimum over both lifts. For each nontrivial subset of the three terminals $0,p,q$, join two smaller subset trees at one common vertex, consider every bipartition and close with the transform. This is the [same Steiner recurrence](nineteen/trees.cpp) with the avoidance masks carried forward. The fourth terminal runs through every transverse vertex. On ties between banks take the difference of the two minimum blocking sizes. Avoiding the exchanged pair on either side certifies an equally cheap common tree. This also supplies a check without pricing a third bank.

The independent archived control reruns both standard charts 276 and 277. Compare equal-price count, common count and signed total at every relevant fourth label, before binning or fitting. The calculation relies on the clades forming a full binary hierarchy. Overlapping families from the expiry problem do not automatically admit this product reduction.

### Prices on the new charts

Fix the old 64 training charts. Use the first 16 distinct eligible permutations from seed 582021 outside the earlier 88, with both macro choices, giving 32 chart pairs after reversing the exposure order. Permute each bin even-first then odd as a second test on those same charts. A candidate may take no preview or **one** of the ten reserved signs before choosing a fitted instrument. Charge one for every preview, even a blank. If the instrument then buys that same second sign, refund exactly one. A first sign would be free at the later stage. A charged instrument may use counts only after purchase. Use rent seven and error price ten. All training ties prefer the first offered choice, including the no-preview control. The empirical errors below are paired outcomes on these charts.

In both orders the fitted policy chooses **no preview**, with training bills 3,115 and 3,001 and fresh totals 2,281 and 1,997. If a probe is compulsory, training in supplied order selects the first sign of bin 0, paying 3,172 and then 2,193, with 36 blank calls. In even-first order training selects the second sign of bin 1, paying 3,035 and then **1,996** including four blanks. Nine physical reuses reduce that latter held total from 2,005. The two directions move by $+27,-28$ from no preview, a one-unit net saving without uniform improvement. The one-call policy could not exploit this ex post improvement at the training price.

Inspection reveals a separate effect. In supplied order force the second sign of bin 3. Allowing reuse changes the learned decision on a negative reply. There are twelve held reuses and eight blanks. Against the no-preview menu the summed [inspection value at fee five](campaign56_anglepick.md#returning-the-actual-decisions-to-inspection) drops from 320 to 130, even as the ordinary held bill rises from 2,118 to 2,280. Two charts with an actual reuse show a strict inspection improvement. Bin 2 gives a degenerate control, reducing 190 to zero by choosing the baseline menu for every reply. These are separate preassigned probe comparisons. Picking a bin by its held result would require new data.

The [old order failures](campaign57_choices.md#a-paid-preview-before-choosing-the-angular-instrument) remain. With all ten pilot positions the two previous populations show 5 and 1 identical reversed pairs, and histogram overlaps 10 and 2. On these fresh charts the counts are 0 and 2 with overlaps 1 and 2. Thus a lack of same-chart collisions in supplied order still leaves ambiguity when chart identity is hidden. Retain the earlier fixed and adaptive break-even prices under their original distinct-payment rules.

## What are the new deep connections between the recurring lines that the past campaigns revealed?

1. **The same observation can carry a different obligation at the next date.** In Walsh, an extra return at a single outsider completes a decision at depth nine, but the decision together with the bit requires eleven on the eight adverse roots. Conversely on 538 the physical repayment of a result can leave a signed pair unresolved. Transfer the terminal test in both directions. Give the next Walsh service a continuation requesting just the outsider that was used. Conversely ask the inventory checker to retain a completion witness only until the next supplier chooses a specific pair. Compare to requiring the whole refreshed list or ledger before that choice. A price equal to the full certificate even on a proper set of possible requests would refute a saving from late selection.
2. **A partial order on events and a memory of the live boundary have different operational costs.** The binary mergers distinguish comparison prices seven and eleven when changing only which old events must still be live. In the shorter-name ballot problem a single adjacency bit supplements the retained order. In the reverse direction, treat the unpinned ballot positions as candidate intervals between two reads of a compiler order. Try to recover the exact three-step failure runs and find whether an indispensable DC visit first defeats the interval description. On the ballot side impose a live-name capacity and seek the first otherwise legal adjacent exchange it removes.
3. **Which relations actually factor?** The angular clade tree allows a product of its children plus one corner edge, carrying a whole family of simultaneous deletion tests. The three-spare catalogue loses three versions on one actual pair and two on the others, invalidating a symmetric edge model. Move the ancestor test to the angular graph by charging closure under descendant loss before taking the minimum blocker. Move the corner calculation back by testing whether any ordering of the catalogue separates it into products with a single legal reattachment. Compare both to the literal graphs at the first discrepancy.
4. **Prices can depend on the date at which a constraint was learned.** The supplier bit buys twelve units before a node is activated and nothing after it. A reset in dispatch can remove inherited warnings, while a forced calendar capacity may remove an endpoint altogether. Try the finite forward and reverse families of legal middle choices on one activated gate. Conversely run the supplier experiment on a calendar whose two middle requirements come from opposite endpoint restrictions. Force a shared intermediate choice before disclosure and compare to disclosing one bit before that date. Keep the actual legal witnesses in both tests.

These experiments use the [Geometry of Context protocol](context/README.md). A support, its presentation and the answers needed by a particular time are separate data. The carrier may be a family of permitted continuations for one objective and a set of simultaneous witness obligations for another. There is no claim of an identified universal object.

## Register

| ID | Actual outcome | Evidence |
|---|---|---|
| `chiral` | The three-substitution ray has loss 8 at order one and $28i/(i+3)$ from two on. A supplier bit saves 12 before activation. | [Ray and gate](campaign58_choices.md#the-three-substitution-mark-on-a-whole-tariff-ray) |
| `comparisons` | Both exposed width-two bills fall to at most 17, exact with five installed questions. A first mark and an adjacency bit per triple recover the date tests. | [Calendars and deadlines](campaign58_choices.md#comparisons-with-shorter-names) |
| `walsh` | At fee one half the exposed exact prices are 16 for service, 17 with final certification and 18 for prior certification. The full two-date envelopes are sharp. | [Eight limiting roots](campaign58_choices.md#certifying-the-refreshed-ors-changes-the-entire-exposed-tariff) |
| `rotations` | Integral and fractional independence determine the graph capacity. At two versions on every odd cycle the continuous dimension after total is three. The catalogue loses three on one actual pair. | [Incidence and loss](campaign58_choices.md#overlapping-expiry-families) |
| `target-code` | Every minimum dictionary recovers its paid graph in all three types. Full demand has tight packings but 27 of 42 punctures admit a three-request gap. | [Punctures](campaign58_choices.md#every-minimum-color-dictionary-recovers-its-graph) |
| `angles` | Both training orders decline a single optional preview. A forced reusable purchase wins by one on the even-first held sum but loses on one orientation. | [Held prices](campaign58_choices.md#prices-on-the-new-charts) |
| `boxes` | Minimal reachable families characterize a single dated bill. Three words suffice for an adaptive gap on the historical windows. | [Calendars and three words](campaign58_choices.md#a-criterion-for-bills-inside-a-calendar) |
| `compiler` | Forbidding DC disconnects two endpoints on 539 but the six-edit transfer needs no third component. Two-round comparison prices on two binary mergers rise from seven to eleven for live stock. | [Physical orders and priorities](campaign58_choices.md#live-stock-changes-which-priority-comparisons-are-indispensable) |
| `dispatch` | The exact paid peak frontier is $58+35-k$ for $30\le k\le35$. Immediate cumulative minimum 1,316 extends to arbitrary lengths. | [Route reduction](campaign58_choices.md#detours-versus-an-overwrite) |
| `stock` | Serial exterior pair balances still cost 65 on 538. Of 150 ordered second openings 55 reverse from the installed word. The only packing failure on the two prefix tapes is on a subset at date 43. | [Balanced openings](campaign58_choices.md#sequential-payments-and-actual-double-openings-on-538) and [packing](campaign58_choices.md#when-a-packing-works-on-every-subpopulation) |

## Next scope

| ID | Discovery question | Controlled test |
|---|---|---|
| `chiral` | Is the three-substitution ray maximal over the full tariff region, and how do common-tree obstructions enter genuine factorization? | Keep the slack-three and gated supplier controls. Compare activation before and after the first invalid. |
| `comparisons` | Can either width-two bill reach 16 with a fresh prefix? Which ballot marks remain sufficient at five writes? | Keep all replacement witnesses and separate failed computation from deadline rejection. Test the first omitted short-name matching and a live-name bound. |
| `walsh` | What is the sharp three-date envelope if the second damaged location persists but is hidden at the third service? | Compare later identification of the refreshed outsider to immediate certification on the eight hard roots and the two-bit location clue. |
| `rotations` | For three or more versions, does the triangle still realize full dimension? Which capacities occur under physical losses? | Test three-key ancestor closures against the star and triangle. Keep both delay laws and measure the first failure of factorization. |
| `target-code` | Which puncture subfamilies certify every nonedge? Does absence of an obstructing triple force elimination on larger paid graphs? | Test every charging puncture on the three graphs and preserve the 27 induced triple controls together with date 43. |
| `angles` | Does any reusable multistage preview pay prospectively, and what changes when a clade cut removes descendants? | Preserve fee and count timing, charge blank calls and keep unseen charts distinct from replay. Check the hierarchy transform against literal small graphs. |
| `boxes` | What is the first adaptive gap without the two-transfer conditioning, and when do several interior bills preserve all endpoints? | Keep the three-word and 43/46 controls. Price intermediate activations on a real compiler path. |
| `compiler` | What is the least information for timed parallel reads when arbitrary encoded answers replace fixed pair comparisons? | Keep the 28 legal supports, timing and scratch controls, the 506 changed ordering and the indispensable DC visit on 539. |
| `dispatch` | Can one optimize all shortest physical routes jointly for cumulative load at every overwrite budget? Do finite horizons reward longer routes? | Use the detour reduction only at its proved horizons. Preserve peak 35, the ten-triple neighboring plane and the zero-guard 79. |
| `stock` | Does any improvement over 65 need simultaneous physical obligations when different signed labels may settle later? Is 63 forced without alphabet restriction? | Keep all second openings and reversible returns, try nonreversible completions, and require nested prefix witnesses over two dates. |

## Research omissions and constraints

### Policy restrictions

None encountered on these ten assignments.

### Interrupted investigations

* **angles, boxes, rotations**. I stopped an early run of the original full angular transform for cost and replaced it with the hierarchy calculation, checking the historical 276 and 277 outputs before using the fresh population. The dense calendar search was interrupted and replaced by bitset tests on the specified two-transfer triples. A broad repeat of the old rotations census proved expensive, so the physical double-loss return uses four actual three-spare representatives. No untested board is counted as a pass. A 240-sample derivative search on the triangle gave no certificate. A separate seventh-grid construction then settled two versions on all odd cycles.
* **comparisons**. The first large noiseless memo search was stopped for resource use. A capped pass and later larger trials are superseded by the archived budgets. A separate tie ordering based on the installed breadth-first questions reached 240,000 calls without resolving the three outstanding trials. Enforcing the actual installed prefix led to the stronger bounds in the chapter. The game fields record call or state ceilings by $-1$ and actual failures by zero. Some runs at smaller fixed prefixes remained unresolved even when a longer one gave the needed upper bound. Revisions of the header trial limits required fresh comparisons of the runs. Earlier output at the old limits was discarded.
* **stock**. The first low-price filter left too many histories under the trial record budget of three million. Changing two tariffs allowed a complete signed-pair exclusion. The additional projection retaining separate result and operand totals stopped at 500,000 vertices. The archive reports the stopping point explicitly.

### Mathematical obstacles

* **stock, compiler**. The price 65 concerns successive unsettled signed pairs on the stated alphabet. A paid term, its signed pair liabilities and the registered labels it can carry are different resources. The stronger termwise projection and unrestricted 63 question remain open. No general completion or exclusion is established for the 95 second openings outside the reversible construction. On 506 there is no optimization over long sequences of swaps. On the priority games all minima concern fixed comparisons and the stated synchronous allocation rule.
* **comparisons, chiral**. The exposed width-two unrestricted bills remain 16–17. Wider unrestricted prices may improve further. The all-order mark bound is sharp on one tariff ray. I have no matching bound on the full tariff region. Attaching the supplier game to gate 66 tests scalar decisions and carries no proof of a chiral factorization law.
* **dispatch, rotations**. General optimization of cumulative load over shortest orders with interior overwrite budgets remains open, as does global dominance under finite positive lookahead. For three or more versions the sufficiently-large-odd argument gives no effective threshold. The graph theorem assumes one common fee in a block and no additional ancestor implications.
* **target-code, boxes**. The certificates prove graph recovery but need only one obstructing puncture per tested pair. They leave the complete incidence of obstructions to future work. Neighborhood elimination is sufficient and happened to decide all tested punctures together with the triple control. A general converse is open. The antichain criterion prices one interior bill. Multiple charged interiors outside the earlier sufficient hypotheses remain open.

### Technical limitations

All thirteen panels have independent matching A and B files against the archived outputs. Seventeen unit tests passed twice. The native programs and integer arguments are reproducible checks. They have no proof-assistant verification. I used single-core duty cycling with temperature holds. Elapsed times include compilation and pacing. They do not measure the relative difficulty of mathematical problems. The code fixes the old numbering, calling rules and training splits. In particular the angular transform depends on a complete binary hierarchy and the paid preview results depend on that specific unseen population and selection rule.

### Scope deviations

* The **boxes** census orders the first gap only after conditioning on three words obtained by the two transfers. The full public-domain first gap was not established. The transfer to the compiler uses the real intermediate DC obstruction. A common contiguous-window step on that compiler is proposed for a later test.
* The **dispatch** transfer to compiler reads compares how resets affect failure runs and connectivity on 539. It does not impose the release-plane moves on the compiler. I found a neighboring support count of ten and a zero-guard control, without classifying the new plane's own obstruction.
* The **angles** preview is single-use before selection, eligible for a refund at one repeated later sign. The result of compelling one preview was measured separately from choosing one. No prospective improvement from training an unrestricted multistage preview is claimed.
* The **Walsh** two-date result uses one fixed list and two fresh words. I extended a pilot checking one outsider from each half to both cross-half choices, giving all 240 conditional games. Searches for upper trees began at depth nine. A recorded nine may overestimate a shallower optimum on an individual easy root. Only the eight hard roots require exact 11 for the proof, and those reject ten. The earlier stale-address and three-copy controls use their original error contracts.
* The **stock** deadline classification concerns individual cuts. It does not construct an optimal nested prefix schedule. The four physical **rotations** checks impose the extra joint losses for comparison. Their ancestor implications rule out directly treating those boards as independent families. These restrictions and the further questions above are carried into the proposed scope.
