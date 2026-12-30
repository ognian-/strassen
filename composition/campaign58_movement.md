# Campaign LVIII · When a first decision constrains the next one

[Forecast](fiftyeight/movement.md) · [Plan](campaign58_plan.md) · [Earlier registers and controls](campaign57_movement.md) · [Checks](../test_composition58_movement.py)

## Reaching the sharpness interval from a prescribed start

[Lifting, repayment and calendar](fiftyeight/movement_entry.py) · [Witnesses and prices](../artifacts/campaign58/movement_entry.json) · [LVII local rate](campaign57_movement.md) · [Hysteresis](campaign56_macroblocks.md)

There is an actual synchronized entrance to the LVII cell where the five-level library fails. It occurs already after **22 reference letters**, allowing the prescribed starting level to vary. This distinction matters because approaching the earlier *particular exact offset* required thousands of letters.

Let $V=3^k$, $h=(R+1)/V-1$ and start at $R_0=5V_0-1$. One explicit choice is
\[
  k_0=17\,367\,931\,768,\quad b=0110101111011111010111,
  \qquad c=0100111110000110010010 .
\]
Here $b$ is the reference parity word and $c$ the companion. All intermediate heights are in $[1/250,5.45]$, with no consecutive zeros on the reference. At the end,
\[
 k=17\,367\,931\,762,\quad
 h=\frac{7316379}{2^{22}}+\frac{6258509}{2^{22}V},
 \qquad (V,R)\equiv(124105,68631)\pmod {2^{17}} .
\]
This holds throughout the progression obtained by adding any nonnegative multiple of $2^{37}$ to both levels. The exact height belongs to
\[
 (22525681143168,22582305900000)/(100000\cdot3^{17}).
\]
The computation checks every prefix by using the exact correction, bounded above by replacing $V$ there by $3^{80}$. A positive reference integer can realize this and any finite legal continuation, since its prescribed shortcut parities fix one residue modulo a power of two. Affine coupling gives a positive companion. The construction permits a chosen prefix. The policy that always takes the first successful control at an intervening return need not make that choice.

### How to lift a prescribed entrance

At a letter $b$ set $c=(R+b)\bmod 2$, replace $k$ by $k+c-b$ and set $R'=(3^cR+c-3^{k'}b)/2$. For the exact height keep
\[
 P_0=4,\quad M_0=0,\qquad
 P_{j+1}=3^bP_j-(1-b)2^j,\quad
 M_{j+1}=3^cM_j+(1-c)2^j.
\]
Substitution gives $2^j(R_j+1)=(P_j+2^j)V_j+M_j$. In particular $P_j$ is odd for every positive $j$ if the reference starts with zero. This supplies the missing converse to the low-bit test.

For a proposed reference of length $m\ge17$, prescribe the final power modulo $2^{17}$. Enumerate its possible exponents $x\bmod 2^{m-2}$ and a proposed drop $d$ between minus the number of zeros and the number of ones. From level $x+d$, evolve using $m$ low bits, losing exactly one retained bit per division by two. Keep the case when the drop agrees. Lifting $x$ by a multiple of $2^{m-2}$ preserves the companion word. For any requested low offset $p$ solve
\[
 3^k\equiv \frac{(p+1)2^m-M_m}{P_m+2^m}\pmod {2^{m+17}} .
\]
The right side already agrees with $3^x$ through $m$ bits by the exact identity. Each of the next seventeen bits selects exactly one lift, since $v_2(3^{2^{j-2}}-1)=j$ for $j\ge3$ by repeated squaring. This proves reachability of **every** low offset at the given limiting height once an initial consistent drop exists. It gives the same conclusion for each open interval containing that limiting height, with the progression started sufficiently high. Any word starting in one has even $P_m$ and requires a separate compatibility test.

The two earlier candidate prefixes of lengths 17 and 18 in the archive have no consistent drop on this level class. The displayed length-22 prefix gives **42** progressions. The small representative above minimizes the starting level among these classes. One can dispense with the search for it by verifying 39 powers modulo successively smaller powers of two. The library comparison independently tests every LVI interval meeting the open cell with the actual bit weights. Every qualifying word needs drop six. In particular `0111011111101111` has counts $(13,7)$ and its one-letter extension by one gives $(14,8)$ here. This latter word is absent at the old exact free example. Both free examples are replayed. To check the actual entrance against the relaxed necessary return tests of LVII, every unperturbed threshold through seventeen letters lies on the grid $1/D$, $D=100000\cdot3^{17}$. The fractional part of $7316379D/2^{22}$ is $109957/131072$, more than $10^{-14}$ in height from the nearest grid point. Thus the two enclosing tests at offsets $\pm 10^{-18}$ agree throughout, including the actual positive correction. Only the displayed two words can attain the rate. Both pass the stricter library with its drift margin. The local six-level obstruction applies to prescribed starts. It gives no global optimality theorem for an unrestricted scheduler or the Collatz conjecture.

## Global lower price of the rooted-triple stock

[Stock and full tape checker](fiftyeight/movement_pilot.py) · [Certificate](../artifacts/campaign58/movement_pilot.json) · [LVI batch prices](campaign56_batchtriples.md) · [Nineteen-address construction](campaign57_movement.md)

**Depth five now requires 18 or 19 addresses.** This is a global exclusion of seventeen, beyond the previous neighborhood of the nineteen-address stock.

The full family consists of 4,214 possible signatures on 492 edited-source and initial-reply pairs. As before each physical supplemental address may be read at most once on a path. One false reply in the entire initial and supplemental sequence is allowed. Every successful adaptive stock still satisfies every simultaneous demand. If two different sources differ on at most two available positions including the initial readings, a common corrupted full reply exists and following its entries defeats any order. Consequently each mask $a$ in the LVI dual must receive at least its prescribed demand $d$.

Two addresses are forced by the demand of two on $\{1341,1425\}$. Subtract them from all demands, truncating at zero. Sum with the old nonnegative weights. Each remaining address contributes at most 2,304, so at size seventeen the entire excess above the necessary weighted sum is only 1,269. A position worth less than $2304-1269=1035$ can never be used. This pool, together with the two forced positions, contains just **603** addresses.

Give the reader all 603 for free on pilot receipt $4\,294\,983\,684$. There are 52 alternatives, some with a wrong reply still available and the others with the error already spent. On asking a position, retain consistent alternatives and move the disagreeing clean alternatives to spent. For each of the two answers require a feasible child. At depth $t$, each distinct remaining source with a clean alternative requires at least $t+1$ continuation leaves after padding to depth $t$, one per first wrong reply or no error. Every other source needs at least one leaf. These requirements must fit within $2^t$. Constant tests can be skipped. Two positions giving the same or complementary partition of all current alternatives are interchangeable, even in a later branch, by permuting their remaining roles and complementing replies as necessary. The exact recurrence visits 49,455 states in increasing address order and fails through five reads even on that enlarged pool. A positive control replays every legal lie using the previous stock on precisely this receipt.

A related obstruction applies at eighteen. Insist on keeping 629, 1419 and 652 from the successful policy as well as the two forced addresses. Recompute the weights of only the remaining demands. Just **179** units are unspent. Retain all addresses within that deficit. The certificate gives thirteen demand masks and integer multipliers on this restricted pool. Their weighted right side is **81** and no address contributes more than **6**. At least fourteen additional addresses are needed, whereas thirteen remain. Removing dominated demands here is safe since a demand $d$ on $A$ follows from $p$ on $B$ if $p-\#(B\setminus A)\ge d$. The all-stock answer at eighteen still needs a proof or a construction.

### Full changed-tape service

On the same six-site [source tape](../artifacts/campaign55/boundarydraws.json) now retain **all eleven tips**. Take each of the 126 six-tip blocks containing tips 0 and 1, all 945 rooted receiver trees and all 105 complementary probes. Flip the first site on tip 0, update, then the second on tip 1. This gives 13,230 requests and 12,502,350 outright joins per change. For each fixed labelled pair the optimum score changes by at most one by retaining an optimal internal assignment and reversing the edit. The proof concerns the joined tree, even if its minimizing profile changes.

Issue the old probes in buckets by *old joined score*. Stop only once that score exceeds the best new value **plus one**. If the true minimum is $v$, the inspected buckets are exactly those with old score at most $v+1$. They include every winner, so the final bound is attained and never passed prematurely. For comparison the prior minimum plus two gives a safe static cutoff. Computation aggregates equal probe profiles and paired old/new receiver profiles with their exact multiplicities. Every relevant old/new rank and all ties remain represented. A physical implementation can use the old profiles as indices. Forming a fresh score bucket per named pair costs as many old joins as an exhaustive pass and therefore cannot pay for itself from just one new service. The counts measure how much can be saved given a retained old service, with 119,070 changed receiver records per edit paid separately. They do not price a complete multi-tape deployment.

| Tip and site flipped | Static cutoff | Updated cutoff | Tied labelled winners | Requests with changed optimum | All grouped joins |
|---|---:|---:|---:|---:|---:|
|0, 0|5,476,924|925,236|276,739|7,986|553,607|
|1, 1|5,195,077|595,131|356,183|7,350|278,447|

These are two different baselines for a cache. Given an old named index, charging one each for recomputing a receiver and for inspecting a labelled pair still saves 11,458,044 and 11,788,149 joins respectively against a fresh ungrouped pass. But even exhaustive grouped evaluation takes fewer joins than the filtered *labelled* response. Grouping by paired profile requires its own organization and expansion of all winners. The stronger comparison therefore needs grouping and indexing priced on both sides.


## Ordered traces after missing and wrong readings

[Signed questions and losses](fiftyeight/movement.py) · [Results](../artifacts/campaign58/movement.json) · [Punctures and shared substitutions](campaign57_sharedmotion.md)

For a fixed hidden chart consider the two marked settings $BC,CB$. The trace signatures of the two measured histories form every directed edge on three vertices in the LVII table. Up to renaming scalars the vertices are $(0,0),(1,0),(1,1)$. Through powers one and two there are 576 chart assignments per directed edge. A reply is a pair of trace values at one setting, in order. Charge one per query, allow $e$ arbitrary corruptions of whole replies and $r$ known erasures shared across the schedule. The chart stays fixed. Then
\[
  \text{fixed cost}=4e+2+2r,\qquad
  \text{feedback cost}=3e+2+r.
\]
At $(e,r)=(1,1)$ these are eight and six. This achieves even reconstruction of the ordered trace edge. It also works for a single signature with the chart meaning given. Identifying which unlabelled original history produced a single signature in an arbitrary hidden chart remains subject to LVII's ambiguity. Fourth powers still collapse. The prices do not count crossings in the common geometric lift.

A fixed schedule needs $2e+1+r$ copies per setting since some distinct edges agree on the other coordinate. Otherwise erase up to $r$ differences and split the survivors between the two histories. Repetition suffices. For feedback, query one setting until some reply has occurred $e+1$ times. It must be true. If $d$ other unerased answers occurred, use $2(e-d)+1$ nonerased copies on the other setting. The worst total is $3e+2+r$.

For a matching lower bound spend all erasures first. Use a central edge with one alternative differing on each coordinate alone, for example $00\to11$ with $10\to11$ and $00\to10$. Respond centrally until one coordinate has been asked $e+1$ times. The other has been asked $d\le e$ times. The center and the alternative differing on that other coordinate retain $e$ and $e-d$ lies respectively. Splitting future differences keeps them consistent for $2e-d$ more questions. For the weaker equality decision include the central equal pair $10\to10$ and the two edges differing in one coordinate. The same lower bound applies. If equality is excluded in advance and the sole request is the constant verdict “different”, no reads are needed. The price is for actual evidence or classification. Dynamic programming in the panel independently tests up to two wrong answers and one loss.

### Two clocks on a guarded cycle

[Increments and sign bounds](fiftyeight/movement_frames.py) · [Six receipts](../artifacts/campaign58/movement_frames.json) · [Previous sign controls](campaign57_strideturns.md)

Extend the original switched energies to the balanced word `ABAAABABBBBA` on 49 labels. Keep the final energy $16\cdot12^2$ and both switch profiles. Independently vary angular stride $s$ and physical displacement $h$ in
\[
 v_i=E_{si+4}-E_{si+4-h}.
\]
The guard is the cyclic independent-set trace with weight $x^{v_i}$ at site $i$. Reflection and interchange send $E_j$ to $E_{-2-j}$, and $v_i$ to $-v_{q-i}$ with $sq=h-10\bmod49$. Thus for invertible $s$ the other trace is exactly reciprocal, including its integer coefficients. This experiment changes the measurement schedule. It does not change the energies or assert that all these clocks arise from the original seven-step interpolation.

| Stride | Displacement | Initial sign | Crossing bracket numerator over 4,096 | Signs at two, adjusted / actual / primitive | Reads at zero / arbitrary common origin / hidden origin |
|---:|---:|:---:|:---:|:---:|:---:|
|12|1|−|4218 to 4219|+ / − / −|5 / 12 / 12|
|12|2|−|none|− / − / −|1 / 8 / 8|
|13|1|+|none|+ / + / +|4 / 8 / 8|
|13|2|−|none|− / + / +|1 / 8 / 8|
|4|1|+|4741 to 4742|− / − / −|13 / 14 / 14|
|4|2|−|6160 to 6161|+ / + / +|1 / 9 / 9|

The initial sign is the sign of the third moment. In every case the first moment vanishes and the root at one has order three. Apply the [partial-sum variation argument](campaign57_strideturns.md) to the anti-reciprocal numerator. Three differences removed at one and at most one further summation suffice. Exact rational evaluations bracket every permitted reversal. On the $12,13$ by $1,2$ square only $(12,1)$ changes adjusted sign. Between 1 and its first root the signs group it with both negative cases. Beyond the root it joins $(13,1)$ instead. The primitive signs at two keep it in the first group. At stride four the displacement determines both the orientation and the crossing date. In this experiment a fixed zero mark improves worst-case response over all origins. Merely requiring both origins to be the same, without specifying which common date will be read, does not improve the worst latency. These are consecutive readings of the actual increments.

### The joined octonionic differential

[Original two-loop domains](campaign57_horizons.md) · [Frame and projector tests](fiftyeight/movement_frames.py) · [LVI heat convention](campaign56_loopedge.md)

Keep the measure $t\,dv$ on $[0,1]$ and both quaternion components of the octonion. On the moving space $B=2\langle i,j\rangle$ restrict the joint comparison
\[
 A_\ell x=((H_1^\ell-I)x,(H_2^\ell-I)x).
\]
Here the holonomies are conjugations on both components by unit quaternions. This is actual multiplication-preserving transport. A one-vertex two-loop complex has exactly this differential. Adding a finite bounded number of isometric segments with the same total holonomy gives comparable positive small singular values by eliminating the intermediate vertices with bounded triangular operations. A separate change of trivialization on each loop would discard the requirement of a common vertex frame.

For axis $n$ and angle $\theta$, each summand of $A_\ell^*A_\ell$ is $4\sin^2(\ell\theta/2)(I-nn^\top)$ on the imaginary part, restricted as a quadratic form. Away from the marks take axis $k$ and angles $\theta_j=(2\pi/5)(1-(1-v)^{r_j})$ for positive integers $r_j$. On the LVII intervals set the angle to $2\pi/5$ and axes $i$ or $j$. For any overlap of length $a$ the kernel in $B$ has trace $4ta$ on multiples of five. Otherwise it has trace $2ta$ for equal marked axes and zero for distinct axes. A single unmarked summand prevents any additional kernel except on null sets. In particular with one fixed off-mark clock per loop, this requires no independence of the intervals.

For positive spectrum count singular values in $(0,\epsilon]$ using the measure trace. With these constant axes the exponent is **one** off multiples of five and **$1/\min(r_1,r_2)$** on multiples. Near zero both off-mark sines have simple zeros. Interior off-mark zeros are simple, including a one-sided contact where a mark begins. The constant positive marked contributions have a gap, and exactly zero contributions are omitted. At $v=1$ the two sines vanish together just on multiples of five, with orders $r_1,r_2$. Taking the square root of the sum of squares selects the smaller order. The marks stay away from both endpoints. These local estimates prove the exponent, including coincident interior resonances. Equivalently the positive heat trace has exponent half as large. For example changing only the second clock from quadratic to linear removes the half exponent from the joint singular count.

There is a different mechanism with the *same individual spectra*. Set the marks equal, $I=[1/4,3/8]$. Take one axis $i$ and transport the other by quaternion conjugation about $k$, rotating $i$ to $ci+sj$ with
\[
 u=(16v-5)^d,\qquad c=\frac{1-u^2}{1+u^2},\qquad s=\frac{2u}{1+u^2}.
\]
This comes from the unit quaternion $(1+uk)/\sqrt{1+u^2}$ acting on both components. The checker verifies all 64 products on each sampled rational frame, as well as the original signed quarter turns. At a nonresonant lap the eigenvalues on each plane over $I$ are
\[
 4\sin^2(\pi\ell/5)(1\pm c).
\]
Indeed the projector sum has trace two and determinant $1-c^2$. The small singular value vanishes like $|16v-5|^d$ at a single point. Thus the joint positive exponent is **$1/d$**, with no moving kernel, although every individual marked operator has exactly its previous spectrum. On a smaller positive overlap put the contact at its midpoint and scale by the inverse half-length. The result is unchanged. With no overlap the contact mechanism disappears. At a multiple of five both marks are identities and the first formula applies. A measured common $G_2$ change of frame preserves the relative angle, whereas a single fixed direction only identifies a line and cannot specify the angle of rotation about it. At a point the marked axis can be reversed without changing either squared comparison. A signed three-form reading can retain that information.

The ambient trace dimension remains $8t$ and a prescribed guarded scalar set in the real direction retains its Hausdorff dimension. These examples separate those choices from the positive exponent. There is no inference of a fractal dimension from a trace dimension. As a calibration the historical associators on $(e_1,e_2,e_3)$ and $(e_1,e_2,e_4)$ still give zero and $2e_7$. Driving an ordinary complex polynomial by their quarter squared norm is a specified scalar coupling. The joined differential uses genuine octonion transport and does not establish a connectedness test for the nonautonomous octonion square map.


## Where another late backup is compulsory

[Both rosters and date prices](../artifacts/campaign58/movement.json) · [LVII packed crossing](campaign57_movement.md#a-second-compulsory-payment-on-the-59-to-78-transfer) · [LVI ordered bound](campaign56_firstvacancy.md) · [Physical incidence](fiftyeight/movement.py)

The 59 to 78 exchange cannot achieve peak 95 in 111 edits under either service rule. Thus the known six-edit construction at 96 stays sharp through **111**. The first possible improvement now costs at least **112**.

Use the LVI ordered charge as the base, at least 108 on every shortened path of either roster. At 95 every occupied date must give a new owner its first service. An edit changes only one date. At the step $\tau(x)$ when owner $x$ first has its earliest date at or after 78, an earlier address is removed. Immediately before, the chain chooses the late mask containing $x$ and follows its member of smallest first late time, with index breaking ties. The chain is simple with distinct masks and decreasing $\tau$. The eight shortened paths retain the following consecutive vertices in this order.

\[
 208,\ 22,\ 166,\ 45,\ 147,\ 78,\ 211,\ 0.
\]

In this section the actual chain also uses the joining masks
\[
 X=\{208,22\},\ O=\{22,155,166\},\ A=\{166,45\},
 D=\{45,147\},\ F=\{147,78\},\ B=\{78,84,211\},\ G=\{211,0\}.
\]
Indeed at 166 only $O,A$ can enter or leave, at 147 only $D,F$, and at 211 only $B,G$. A detour through 155 or 84 would use the same mask twice. The branches through 106 and 172 end at 45, and 116 ends at 78. None provides an additional chain section. The two sides join only at $X$. Every displayed edge already receives a separate late-installation charge in the base. For the fresh edges the selected first replacements in $C$ are disjoint from their owners. No later installation of a chain mask receives the initial chain credit again.

Work at the instant immediately before $\tau(208)$. By [the packing](campaign56_latepacking.md), $X$ serves 22 with another 22 later. In the independent set of 83 owners only $O$ and $J=\{22,162,190\}$ can hold two and $X$ holds none. At least one double is present and must be late. With only one double present the 83 owners occur exactly once.

* Ever displacing **both** dates 79 and 80 pays two extras, their second singleton and second restoration. With one double present at the crossing its two exclusive owners must be supplied again after the crossing to return the unique double to its early address. The two payments are separate. A second 166 payment cannot be the previously paid late $A$, which came before the crossing. With both doubles present there is at most one duplicate, forcing at least three new payments among the four exclusive owners. None of their fresh replacements can combine two of these owners.
* Otherwise exactly two mutable late dates are available, denoted $l_1=78<l_2$. With $J$ as sole double its late installation, the separate repeat replacements of 162 and 190 and the LVII extra 166 payment give at least four. With $O$ as sole double it is at $l_2$. Its post-crossing replacements of 155 and 166 pay two. LVII proved at least one further payment among the singleton, repeat or backup insertions at 78 and 147. We show that equality at three extras is impossible.

Suppose only these three extras occur. Up to the crossing there is exactly one additional payment, at 78 or 147. In particular there is no repeat or uncharged new installation for 45, 211 or 22. An original installed late must either pay as one of the displayed chain edges or use this additional payment. Original early restorations must stay put whenever no new payment is available for that address.

1. When $O$ is installed at $l_2$ before $\tau(22)$, 22 is still early. Owner 155 has no other supplier except a singleton. The first replacement singleton for 155 must be early since it replaced an early original and cannot introduce 155 later while that original is present. There is no second singleton before the crossing. Thus $O$ introduces 166 at $l_2$, with no earlier 166. Its prior cover can only be $A$ at that same slot. A late $A$ before $\tau(166)$ in turn must introduce 45. Between $\tau(45)$ and this introduction, 45 cannot move from $l_1$ to $l_2$ without a later backup already present when $l_1$ is vacated. Only $D$, the unused late copy of the original at 54, or another additional write could supply this. The original at 54 would cost another payment. Consequently the unique paid $D$ must also be at $l_2$ before $\tau(45)$.
2. On entering $l_2$, $D$ introduces 147 because 45 is early. At the crossing 147 has returned early or received a separate supplier, since $X,O$ occupy both late slots. The physical $D$ cannot be at both addresses. Its removal from $l_2$ requires coverage by a singleton or $F$. No such earlier coverage can persist across its introduction. The compulsory late $F$ preceded this introduction, since $D$ can only enter after $\tau(147)$. Hence the replacement of 147 **after** $D$ enters uses the one remaining extra payment. This excludes every prior repeat or auxiliary payment at 78 and 147.
3. Before $D$ enters, the only other cover for 147 is now the unique $F$. It has to be at $l_2$, since $D$ must introduce 147 there. Likewise $F$ before $\tau(147)$ introduces 78 at $l_2$. The prior late $B$ covering 78 therefore has to be at $l_2$. A late backup from the original at 74, a repeat of $B$ or a singleton 78 would need an extra charge before $D$. An early copy remaining in service would prevent $F$ from introducing 78.
4. At installation of $B$ before $\tau(78)$, 78 is early and 84 has only its early singleton as an alternative supplier, exactly as for 155. Thus $B$ introduces 211 at $l_2$. The compulsory $G$ was already paid before $\tau(211)$. It cannot remain at $l_1$ when $B$ introduces 211 at $l_2$. Yet $B$ must leave $l_2$ before the crossing, and cannot return early until 211 has another cover. This needs a new $G$ or singleton 211, distinct from every allowance above. This is the contradiction.

These steps use the time of **installation** and the obligation to introduce a fresh owner at the installed date. An inactive duplicate before the new mask would vitiate the argument, but would also prevent the new mask from earning the indicated owner. The proof leaves the existence question at peak 95 open.

### The second interruption

Use the [width-sixteen board](campaign56_batchtriples.md) with initial offset two from the first exhibited branch. A reply date $i$ has $16-i$ options. Literal unrestricted removal of two options makes the last branch $i=14$ infeasible. In the priced version retain at least one, or equivalently use two removals only for $i\le13$ and one at 14. For each initial choice $k$, sort all possible continuation bills and take the third smallest at the earlier branches. If $D$ is the prefix list and $c=D_k$ for $k\le i$, $D_0$ otherwise, the bill for option $j\ge i$ is
\[
 D_i-c+\max(D_{15}-D_j,\ \mathbf1_{j>i+1}(D_{j-1}-c)).
\]
For $i=14$ the second price is $D_{14}-c+5$. The table stores the robust maximum over $i\le13$ and the three cheapest options at one maximizing branch. Adding the final one-loss bound does not alter the minimum. The old $k=4,5$ gave 64 and 70 with one withheld date. Now the prices are **108 and 86**, and $k=6$ wins at **84**. Thus even the ordering of the two old proposals reverses when a second decision can be hidden.

## Actual directed work on all four leaves

[Traversal and terminal repair](fiftyeight/movement_walk.py) · [All branch totals](../artifacts/campaign58/movement_walk.json) · [LVII nomination](campaign57_movement.md#reopening-the-physically-priced-raw-branch)

Retain the original walk and its two capacity costs. Every global consistent permutation inside 50 through 66, including every tied policy in this protocol, costs at least **536 per tuple** on the 116,820 tuples, improving the earlier 394. The sum of per-tuple floors is **90,228,420**. This charges directed traversal alone. It does not impose a lower bound of 536 on an alternative algorithm solving the underlying scheduling problem.

For a memoized query at remaining mask $M$ and depth $d$, the difference $|M|-d$ stays fixed along its recursive calls. In the opening it is 41. At position $j=1,\ldots,47$ it is $39-j$. Thus the successful lookahead at position $j$ needs at least $\min(8,47-j)$ distinct paid continuations even when a particular call comes from memory. The opening separately pays the root frontier and at least the greater of six and the four frontier widths after gates 24, 31, 37 and 41.

Until the first selected movable gate, the chosen successors are independent of every legal renaming. Fixed names are tried in the same order and the existence of a continuation is independent of enumeration. The opening checks the paired condition on the entire indicated frontier. Pay the actual width of every forced frontier, including the first at which a movable gate wins. Thereafter charge one per advance. Every failed memo key in a wholly fixed choice has to exhaust all its arcs, since failure is existential rejection. These keys and their mandatory unsuccessful descendants are independent of internal enumeration. They cannot overlap the successful chain's paid keys. The panel adds each such width once by its mask and depth, separately from the opening. It checks the resulting bound against both actual runs on every tuple.

Keep questions 41, 16 and 34 and the old four names $12,14,15,3$ on their own leaves. Permit substitution of the LVII nominated order on any subset and independent decisions to repair each leaf. Price the two questions per tuple, raw work, any repair work, 1,000 per unit of service on both capacities, and setup 48 per distinct order. The resulting 256 scripts give these optima.

| Maximum names | Bill | Capacity 14 | Capacity 15 |
|---:|---:|---:|---:|
|1|14,554,899,562|9,189,631|5,136,218|
|2|14,554,206,585|9,189,341|5,135,928|
|3|14,554,023,793|9,189,173|5,135,904|
|4|14,554,010,728|9,189,173|5,135,904|

Only four scripts match **both** original capacities. The baseline wins even without enforcing that equality. Replacing just the first order by the nominee adds 234. On the third leaf the new order even saves 11,379 raw steps, 48 units at capacity 14 and 16 at capacity 15 before repair. With repair the service changes to **168 and 24 more**. The reversal explains why raw screening by itself cannot certify the deployment choice. The three-name script uses the nominee on the first two leaves while keeping exactly the old service.


## Two possible deletions and the cost of the first physical step

[Editable tables and physical receiver](fiftyeight/movement.py) · [Data](../artifacts/campaign58/movement.json) · [Ordinary recovery](campaign56_onedelete.md) · [LVII one-hole reduction](campaign57_movement.md)

On an $n$-site interval board with $t$ named arrivals retain, in label order for every unordered pair to omit, the set of possible $n-t+2$ holes after that omission. At $t=n-1$ these are precisely **three-hole** tests. The tuple is a necessary and sufficient state for all subsequent refills and up to two optional omissions when $t\ge3$. At two names retain the single responses, and before then the literal.

Indeed a hole set $H$ is possible exactly when for every interval $I$ its occupancy is at most $|I|$ minus the number of unremoved jobs confined to $I$. Removing holes and applying Hall to the union of any collection of job intervals proves sufficiency by connected components. Thus pinning every hole by singleton refills distinguishes unequal languages. The hole sets determine all ordinary refill questions by asking whether the added arrivals can use some such set, extending a partial refill on the unused holes. With one deletion fixed, the resulting vector of ordinary languages after a further deletion recovers the first-deletion language by the LVI theorem, since at least two names remained before the second deletion. Repeat on the single-deletion vector to recover the ordinary state. Appending a new job updates each old pair language directly. A pair involving the new job uses the recovered single response. This establishes closure before the deletion dates are known. The argument iterates for $k$ deletions with $t\ge k+1$.

At five sites the counts for zero through five arrivals are **1, 15, 225, 3,375, 47,719 and 515,007**. The first loss of distinctions occurs on the three-hole board. The checker verifies the bijection between every relevant ordinary Hall profile and its literal hole language before taking tuples. It recovers the three- and four-site counts including 8,873 at four names on four sites. For $D_t$ states and alphabet size $L=15$, the last lookup has $\binom{t}{2} D_t L^{7-t}$ possibilities when the pair is removed at once. The installation includes each editable transition table, the response to each unordered pair of deleted names, then ordinary refills. Moving from four to five names raises this last lookup from 966,309,750 to 1,158,765,750 possibilities and installed size from 2,870,793 to 50,510,070 bits.

### Physically disclosing one lost row

At every one of the fourteen terminal orders in the [cap-thirteen panel](campaign57_erased.md), suppose either row 3 or row 11 is lost. With disclosure exactly after one more swap the optimal total is **two**. With both rows lost the shortest physical repair is **three**, and **no optimal first move for one problem is optimal for the other**, at any terminal order.

In the first order, one must start at swap 5 to retain the two-step guarantee. Next choose 4 or 13 according to the answer, costing exactly one bit if the branches must finish at step two. A single blind word repairing either loss cannot finish by step two. The word $14,13,5$ repairs both at once, and 14 is the only possible first move at that length for simultaneous loss. If one first committed to 5, undoing it and taking the three-step path gives an upper bound of five. The proof excludes three after that commitment. It leaves the forced first-step question at four open.

To see why these tests are integral, let $B$ be the original independent square of determinant magnitude two and $C=2B^{-1}$. On losing one of these rows the corresponding column of $C$ is primitive, so observed scalar products must generate $\mathbb Z$. On losing both, projection of $\mathbb Z^{30}$ by their two columns contains $2\mathbb Z^2$ since $BC=2I$. The two columns have the same nonzero parity, so this projection is exactly the index-two equal-parity lattice. Its kernel is precisely the span of the surviving original rows over $\mathbb Z$. Indeed a rational expansion in those rows could have half denominators only if it used the unique dependency modulo two, which involves both lost indices. Hence gcd two of all projected two-row determinants is necessary and sufficient. The checker rebuilds $B$ and all legal observations from the physical windows and enumerates each possible swap up to and including the optimum. The blind answer for a single unspecified loss and the answer for a double loss coincide here. The underlying lattice tests differ.

## Paying the entire directory and revisiting the deadline

[Page optimization](campaign56_mixbank.md) · [Exact prices](../artifacts/campaign58/movement_entry.json) · [Deadline experiment](fiftyeight/movement_entry.py)

Return to all 17,986 fresh requests on 2,580 distinct keys. Building a record may use the installed pages. Whenever the supplemental directory is opened, charge at least one per lookup, including hits **and misses**. Empty installations bypass this stage. In this interface every positive integer pair of hit and miss prices has the same joint optimum. **Use pages alone.**

To see this without searching the page layouts again, give every mixed solution free reads first and cost its records by the old unassisted build. Its bill is bounded below by the earlier exact mixed optimum. A root visited $v$ times in construction can save at most $v-1$ using the installed pages. The gain from single-request records is nonpositive under the revised charge, since an exact winning prefix still has to be constructed using the same installed walk one was trying to avoid. Discard these. Even without buying pages the remaining capacity admits at most $\lfloor(B-632)/40\rfloor$ records. Grant installation credits for the largest eligible roots up to that count, and add at least 17,986 units.

| Bits | Free-read old mixed optimum | Maximal credit allowed | Lower bound with directory | Winning page bill |
|---:|---:|---:|---:|---:|
|1,424|235,092|2,219|250,859|235,603|
|1,488|234,455|2,440|250,001|235,299|

The winning page lists are replayed. With free misses and free hits the old frozen layout and revised construction gave 235,075 and 234,403, both cheaper. A selective routing question deciding *whether* to look in the directory would change the proof.

For the other clock retain three spares, two expiries, the eleven-key baseline, four to six fees in $\{1,2,3\}$ and the final total. Recompute the level-24 accepting set after each possible prefix of `110` copies. A sensor at $j$ asks whether the adjacent acceptance pair $24-j,25-j$ was ever observed at an interior boundary. The recurrence for the surcharge is
\[
 V'_i=\min_{0\le a\le3} \{a f+\max(V_i,4(14-a)+V_{i-1})\},
 \qquad V_0=0,\quad (V_1,V_2)_{\rm initial}=(44,44).
\]
Each pair of histories agreeing in total but differing in final $V_2$ supplies a set of separating sensors. Exact minimization hits every such set. The four-fee control has 63 distinct obligations, 22 minimal by inclusion, with five minimizing six-sensor panels. **Every one of these panels first fails at five fees**, missing two obligations. The first panel identifies `23122` and `23131` at total ten although their prices are 111 and 112. Six sensors still suffice, now uniquely $3,4,5,7,8,9$. At six fees there are 227 obligations, 27 minimal and two minimizing six-sensor panels. Thus the failure is in the choice of a first optimal set, without an increase in the single-horizon minimum.

With all three horizons considered at installation, **seven sensors** are necessary and sufficient. The unique six-panel for five also works for six, but does not work for four. Adding sensor 6 to it includes one of the four-fee optimum panels. More sharply, in archive order the additional installation counts needed to preserve each first optimum and serve all three horizons are $1,1,2,1,1$. For the third choice $\{1,2,4,5,6,7\}$ no single addition works. The three cheapest additions are $\{3,8\}$, $\{3,9\}$ and $\{8,9\}$. The check tests these claims against every minimal obligation on all three calendars. In particular a cheap seven-key deployment serving each horizon may fail to contain the unique optimum subset for five. An obligation to use only six installed keys on each deployment is an additional service requirement.


## Withdrawal after prepayment

[Two games and a reserve](fiftyeight/movement_prices.py) · [Quotes, out-of-fit jobs and costs](../artifacts/campaign58/movement_prices.json) · [Prior disclosure control](campaign57_display.md)

Keep the nine-date game, two public expiries and both early and late installation of active routes. On date $i$, denote an early mask and pending order by $a$. Charge 40 per early installation and the pending price if ordered. A stop just after a pending order includes both. A nonexpired pending order ordinarily discloses a quote. Otherwise one may buy the current reading or act blind. After a blackout neither reading is available at this date. Late installation costs 70. Whenever a public expiry is legal the adversary may use it, even against an empty order. The spent-money test uses remaining credit at every branch.

Write $F_i(a,z)$ for the worst legal normal response after choosing $a$ with future value $z$ and $H_i(a,z)$ for the disabled response **still charging the order and installations**. Both include the early-stop branch, scored relative to the intact optimum for that stop. With $N,L,P$ for no right left, known before purchase, and after prepayment respectively, the recurrences are
\[
 N_i=\min_a F_i(a,N_{i+1}),\qquad
 L_i=\max(\min_a F_i(a,L_{i+1}),\min_a H_i(a,N_{i+1})),\qquad
 P_i=\min_a\max(F_i(a,P_{i+1}),H_i(a,N_{i+1})).
\]
The nominal [fixed-date lower controls](campaign57_movement.md#a-blackout-on-one-calibration-date) continue to apply since $P\ge L$. The ceiling-based late-disclosure control agrees exactly with the corresponding earlier solution. All values below are worst-stop premiums in ms rounded to whole units. Each fit uses paired gains and recomputes the intact horizon optima with the corresponding fees and available credit.

| Fit | Credit available | Intact | Withdraw before | Withdraw after |
|---|---:|---:|---:|---:|
|Concurrency rectangle, paired old ceilings|600|4,465|8,664|9,007|
|Concurrency observed skew|570|5,296|7,657|8,017|
|Concurrency and order, observed skew|570|5,296|7,657|8,017|
|Lifetime observed skew|570|4,112|6,566|6,594|

For the last three rows use the recorded A jobs only, rounding each measured fee up to a multiple of 25 ms and retaining 30 ms of the 600 as reserve. Restrict the rectangular gain bands by the observed difference of the two gains within the group. Reusing the archived B jobs as a disjoint receipt, the fee ceilings fail in eight cells, the largest by 99.789 ms. B also leaves the concurrency band on eight dates and the lifetime band on seven. The lifetime policy clears 5,201 before the loss in its own model. None clears it after the loss and this reanalysis supplies no measured validation on a fresh machine. No new timings were taken during the paced run.

## Pricing rare temporal actions

[Archived population](campaign56_latereward.md) · [New address curve](../artifacts/campaign58/movement_prices.json) · [Search and counting](fiftyeight/movement_prices.py)

The pre-fit native directory check found no T32 compatible prefix and no cohort past T38. Thus the original temporal counts stay retrospective. Keep the pinned physical clade question, address 41, the six-tip cut, rewards nine and ten, and individually selectable rewards. The first clade decision isolates 97 high starts. Among them exactly six require accepting only at reward ten, since their cost is 19. The other high starts reject at both rewards. There is at most one exception in any of the eleven archived cohorts.

A stored supplemental decision can therefore be much smaller than a second independent bit at every start. Require exact answers for every high address, given its first response, cohort and local high rank. Count the words necessary for universal recovery on the declared population class.

* With six exceptions at arbitrary high positions there are $\binom{97}{6}=988\,172\,368$ possible masks, so 30 bits suffice and are necessary.
* With at most one per cohort, given the high counts $h_i=(4,15,9,7,10,9,9,10,11,5,8)$, the count is $[z^6]\prod_i(1+h_i z)=185\,464\,547$, needing **28 bits**. Rank masks in lexicographic order, using the same product on the remaining cohorts for each branch size. If six productive cohorts are separately named, that name costs nine bits by enumeration and the archived locations inside them cost nineteen more. This latter split has variable second length depending on the selected cohorts.
* If the reader can physically test entire public cohorts $J$, a standalone code serving the other addresses must cover every pattern there with between $\max(0,6-\#J)$ and six exceptions. Sum those coefficients over $i\notin J$ and round the logarithm up. Each partial pattern extends, and any two differ on an actual individually priced action. This lower bound does not require the reader of a stored position to know the outcomes of tests elsewhere.

Enumerating the 2,048 public choices of $J$ gives, for example, 24 bits with 24 physical tests, 18 with 42 tests, 11 with 62 and zero with 97. Use the same tariff as LVII, 880 for the first decisions, one per stored bit and two per additional measured ancestry with its reply retained. The whole supplemental word then beats each partial-inspection option if already available, costing 28 compared with 194 for the high-only second clade test, or 117 for eleven pooled flags and 53 high-only tests. A full two-bit clade measurement on all 440 starts without high branching would need 880 additional units. These figures require the address ranks and the exceptional list in advance. If one must discover the exceptional locations by probing, that cost must also be paid. No held-out predictive advantage is inferred. In particular LVII's trained cohort flags still earn zero on the six high reserve tests and miss the two reserve exceptions.


## The third Pascal contact and the end of the two-triangle jump

[Certified continuation](fiftyeight/movement_pascal.py) · [Event boxes and guards](../artifacts/campaign58/movement_pascal.json) · [LIV ten-arc proof](campaign54_metric.md) · [Divided difference](campaign56_jumplens.md) · [LVII extension to 27](campaign57_movement.md#beyond-the-right-hand-pascal-contact)

The first failed endpoint test after 27 is harmless. The next one changes the maximizing support. **A moving interior tangent then continues the jump to coalescence.** Use the same real coordinates $m,n,w$ as in LIV. The new events, rounded for orientation, are

| Event | $m$ | $n$ | $w$ |
|---|---:|---:|---:|
| A changes which part of the arc gives its maximum |27.975142885289|32.047321915785|5.679703164063|
| B leaves H for the moving tangent |28.123459868464|32.118495399980|5.692350633759|
| A and B become the same optimizer |30.729865251648|33.344827121587|5.908244679766|

To explain the distinction, write $Q=m+w$, $d=(x+t)/(1-xt)$ and let $R,P,Z,S,H,J$ retain the LIV meanings. The first $b=0$ arc of $X^2+3Y^2=1$ has parameter $a\in[m,Q]$. The maximum of $X+dY$ on the whole ellipse occurs at $Y/X=d/3$. Thus the endpoint $H=W(Q,0)$ controls the first arc when
\[
 e(x,t)=9(1-xt)^2-(2Q+1)(x+t)^2\ \ge 0,
\]
provided the maximum stays away from $m$ as certified. The whole ellipse passes whenever
\[
 12xt-(x+t)^2\ \ge 0,
\]
by squaring the positive support bound $\sqrt{1+d^2/3}\le(1+xt)/(1-xt)$. For A this stronger test stays strictly positive on the first chart. Hence the zero of $e(x_A,t_A)$ is only a change in **how one verifies** enclosure. For B there is equality already at H. Once the maximizing ratio enters the open arc, any distinct interior maximum on that old placement strictly exceeds its H value. In particular reusing H as the sole contact beyond the second event would certify an inadmissible placement.

### The replacement support and the collision

Keep $F_U(x,t)=xt-\alpha_U(x+t)+\beta_U$ and $f_U(x)=\alpha_U+\rho_U/(\alpha_U-x)$. Write $r,p,s,z$ for the $\alpha$ coordinates of $R,P,S,Z$. The new tangent on B satisfies
\[
 \lambda=5+2\sqrt6,\quad t_B=\lambda x_B,\quad
 x_B=\frac{2\beta_R}{(1+\lambda)r+
       \sqrt{(1+\lambda)^2r^2-4\lambda\beta_R}},\quad c_B=f_P(x_B).
\]
Indeed $t>x$ selects the upper slope root of $12xt=(x+t)^2$. Substituting it in $F_R=0$ yields the quadratic. The first root is selected by the strict vertex guard. Use $L=W((9/d_B^2-1)/2,0)$ in the outer comparison. At $e(x_B,t_B)=0$ the tangent is H itself, so the two systems agree. After this event $e(x_B,t_B)<0$ and $d_B/3<1/\sqrt{2m+1}$, putting $L$ on the permitted arc.

Solve $g_A=F_S(t_A,c_A)=0$ and the regular divided difference $\Delta=0$ as in LVI. On the tangent chart $F_R(x,\lambda x)$ decreases throughout the tested interval of left vertices. Before coalescence $x_A>x_B$, so $t_A=f_R(x_A)<\lambda x_A$ and A still encloses the whole ellipse on this side. For the lower side $F_Z(x,f_P(x))$ has derivative bounded below by
\[
 c_B-z-(z-x_B)\rho_P/(p-x_A)^2>0.
\]
Thus the $Z$ inequality on B also stays valid all the way to equality. The old signs on the other arcs are strict, including those at the other $b=0$ support J.

On dividing the cleared middle comparison at the midpoint by $(x_A-x_B)^2$ its lower margin is
\[
  \frac14 F_P(r,s)
  \left(\frac{\rho_R}{(r-x_A)(r-x_B)}\right)^2>0 .
\]
This test stays strict at coalescence. The geometric midpoint comparison itself is used only while the interval has length. The two outer concave comparisons with pairs $L,P$ and $R,Z$ exclude all alternatives except the contacted vertices as in LIV. At coalescence the middle interval vanishes. The two outer tests force a unique triangle. Every edge retains an interior contact. Prior to this point there are exactly two maximizing triangles along the graph. The determinant and width derivatives keep the LVII signs, so A wins locally below the jump at fixed $m$ and B above. At the change of support the two side tests agree to first order since the derivative with respect to the maximizing arc parameter vanishes at tangency.

There is also a negative conclusion just beyond coalescence. Continue the **formal equations** to $m=30.75$. Now $x_A<x_B$, hence $t_A<t_B$. The strict outer exclusions act on $(r,t_B)$ and $(t_A,s)$, together covering the entire possible range. The lens bounds and positivity at $r,s$ do not use the ordering of the candidate contacts. No enclosing triangle attains this formal width there. The best actual width past the collision requires a fresh chart.

### Verification convention

The verifier isolates roots of the two graph equations plus the corresponding event by outward interval arithmetic in three variables. Adjacent slabs identify a single graph by a centered two-variable contraction at fixed $m$, with the entire $m$ drift included for a large box and $10^{-7}$ coordinate radii at its ends and center. At a shared event both descriptions enclose the same three-variable box. Away from events signs are certified by direct enclosure or central margins checked against derivative times radius. Near each possible zero the event derivative is strictly negative. The implicit slopes of both coordinates stay positive. The H graph uses 63 slabs and the tangent graph 148, with contraction ratios below 0.733 and 0.697. The rescaled midpoint margin exceeds $0.00000394$ throughout. Stored integer bounds use scales $10^{10}$ for graph contractions and event slopes, $10^{12}$ for isolation contractions, $10^{14}$ for strict guards, $10^7$ for graph slopes and $10^{23}$ for isolated coordinates. The old H extrapolations in `old_support` are diagnostic proposal boxes only. The decisive failure follows from strict maximization on the actual ellipse. Prior event boxes and the $m=16$ section are checked against the earlier archives.


## Returning to the 572 degree choices

[Forest budget](fiftyeight/movement_palette.py) · [First two palettes](../artifacts/campaign58/movement_palette.json) · [Other paired triples and placement control](fiftyeight/movement_tail.py) · [Counter records](../artifacts/campaign58/movement_tail.json) · [Earlier exclusion](campaign57_bothends.md)

Retain [all 1,389 degree and sum candidates](campaign56_tailguard.md) as the starting list, with $b$ the number of nonsingleton paths and LVII's full exclusion at $b=3$ index 8. At $b=3$ any candidate has 25 positive gaps on its three nonsingleton paths. A shortest possible such path has three gaps. Ask if **two** paths can both be this short, forcing lengths $3,3,19$. This intervention tests the coupled endpoint budget on a full shape, independent of how any eventual unmarked sites are ordered around the circle.

For each endpoint pair $a<c$ and each interior $v$, require $a+v,v+c$ in the assigned adjacent sums and $a+v+c$ outside them. The nine palettes admit $27,26,29,32,32,23,26,19,21$ triples in order. Disjoint paths must use six distinct gaps and six distinct nonsingleton sums. This leaves $10,20,18,27,22,9,8,1,0$ unordered pairs. For example index 7 forces $(9,33,14)$ and $(12,32,13)$. Delete both paths, reserve **all** six distances along with every singleton and remaining adjacent sum, and run LVII's two-ended search on the last path.

Here the unpaid triple values have constrained **centers**. At a partly occupied interior take its fixed neighbor and each admissible remaining neighbor. At an isolated interior take every admissible pair from different partial paths. Reject already consumed triple values. Similarly each unfinished endpoint can pay only an actual admissible adjacent sum. Every completion gives an injection of remaining centers into triple values and of remaining endpoints into adjacent sums. Find the cheapest possible sum for each injection separately. Insert values in increasing order and keep a value exactly if it augments a matching to distinct centers. After each prefix of the ordered values the matching has the largest possible size there by alternating-path exchange. Its $j$-th retained price is therefore no larger than the $j$-th in any full assignment. If either matching is deficient, or their combined minimum exceeds the unpaid amount in
\[
  \sum_{\rm triples} T+\sum_{\rm endpoints} A(e)=2\sum A-\sum_{\rm interiors}v ,
\]
reject. This retains LVII's scalar budget and every actual partial-path distance. The independently affordable assignments may still disagree about neighbors or share vertices illegally. Only the complete physical path can certify success.

At index 7 the forced pair fails after 1,388 nodes. The new matching test rejects 81 nodes and the old unassigned budget rejects none. All eight pairs at index 6 fail as well. Over all nine palettes, **all 115 residual searches finish without a solution**. The counters record 381,958 nodes, 463 early rejections by the original unassigned budget and 29,371 additional rejections by the two matching checks. The largest completed residual uses 7,760 nodes. The deepest joins reach 15 of 18 steps. Thus lengths $3,3,19$ are impossible throughout the entire three-path family, before testing antipodes. A whole-palette exclusion would also have to cover lengths where at most one path is this short.

The final physical question is whether at most one antipodal pair survives. In a tight layout with the contiguous tail beginning at $L$, its two fixed extreme sites require checks at $L-286$ and 285. These are additional to internal differences 286. The paired-triple exclusions act earlier. For a strict control with saving 32, place the older four long paths with the remaining singletons in 539 consecutive sites at length 572, leaving 33 blank. The [full observation test](fiftyfour/rulers.py) verifies 162,403 cases by a direct stem hit and 903 by difference and cut replies, covering all 163,306 pairs. Another order with the same distances has antipodes beginning at 122 and 176 and is rejected. This is a one-unit weaker saving. It cannot provide the requested 33-gap common lift.


## What are the new deep connections between the recurring lines that the past campaigns revealed?

1. **The price of an address can rule out its use before search.** The dual for the simultaneous tree queries, carried into feedback, excludes every installation of seventeen. Conversely the failed pilot shows that any depth-five design has to retain an address too expensive for that budget. The directory uses the reverse inequality, granting every possible installation credit and still finding misses decisive. Prospectively use cumulative credit as the first branching rule for eighteen addresses. In the opposite direction let an early selective address bypass paid directory misses and test whether a small hitting family survives that tariff.

2. **Sharing a first move and sharing a complete continuation are separate tests.** The fourteen erased receivers admit a common first swap for either known-later loss, but each optimal simultaneous repair starts elsewhere. On the calendar the third optimum demands two extra keys while every other first optimum can survive with one. Both results require the time of disclosure. Test the calendar policies when the horizon is learned after the first accepting boundary, and return its obstruction test to the damaged integral receiver by freezing the first two swaps and charging any required reversal.

3. **Single-site prices can miss information in a joint measurement.** The measured loops have identical individual spectra but an adjustable joint small-singular-value exponent. The signed trace keeps a real cost distinction under the two clocks even at the same primitive sign. At the Pascal collision a change of dominant arc initially has no effect, followed by a genuine tangency and a vanishing interval. The tests improve when measurements retain how the support approaches equality. Next fit a prescribed order of relative-axis contact to a signed loop projection and check its joint exponent independently. Conversely use the frame distinction between a moving and a fixed maximizing direction to locate the first new supporting point past the Pascal collision.

4. **Reachability is stricter than a compatible observation, but extra precision can restore it.** The consistent-drop test excludes the two earlier trial prefixes and yields 42 residue progressions for a different one. In the owner transfer the paid mask must introduce a new owner at installation. The same final coverage lists can misprice a path when this date is forgotten. Test consistency of drops along two consecutive constrained blocks, and test the converse on the owner board by charging a joint placement for every forced pair of successive cover dates. A common abstraction here is an admissible transition at a specified date, with different physical legality checks in each problem.

## Register

| ID | Actual outcome | Evidence |
|---|---|---|
| `knots` | Feedback recovers the ordered edge at two settings in six replies versus eight fixed with one loss and one lie. The joined frame exponent can vary at fixed individual spectra. The shortest two paths cannot both have three gaps on the tested 572 shapes. | [Signed game](../artifacts/campaign58/movement.json) · [Clocks and loops](../artifacts/campaign58/movement_frames.json) · [Paths](../artifacts/campaign58/movement_tail.json) |
| `search` | Two optional omissions give 47,719 and 515,007 states on the last two five-site levels. On every terminal order the shortest single and double repairs have disjoint optimal first swaps. | [Holes and losses](../artifacts/campaign58/movement.json) · [Physical check](fiftyeight/movement.py) |
| `collatz` | A length-22 prefix from the prescribed offset reaches the six-drop cell on 42 progressions. Charging every directory read makes the page-only policy optimal. Five fees first defeat every old six-panel. | [Entrances and prices](../artifacts/campaign58/movement_entry.json) · [Construction](fiftyeight/movement_entry.py) |
| `phylo-invariants` | All seventeen-address stocks fail at depth five. Eighteen cannot retain 629, 1419 and 652 together. Both changed sites are priced on all 126 labelled six-to-five splits with every tie retained. | [Dual and visits](../artifacts/campaign58/movement_pilot.json) · [Checker](fiftyeight/movement_pilot.py) |
| `continuation` | The first possible peak-95 path now costs at least 112 edits on either roster. The two-loss checkpoint charges 108 and 86 at the old starts, with 84 optimal under one surviving option. | [Charges](../artifacts/campaign58/movement.json) · [Proof](campaign58_movement.md#where-another-late-backup-is-compulsory) |
| `display` | Prepayment increases the concurrency control from 8,664 to 9,007 ms. No narrowed fit clears 5,201 after withdrawal. Eight fee ceilings fail on the archived B jobs. | [Robust games](../artifacts/campaign58/movement_prices.json) · [Algorithm](fiftyeight/movement_prices.py) |
| `temporal-actions` | Six exceptions need 28 fixed bits with the cohort counts and one per cohort at most. Enumerating all cohort choices prices partial tests. No new compatible native cohort. | [Addresses](../artifacts/campaign58/movement_prices.json) · [Population](campaign56_latereward.md) |
| `smooth` | The directed lower bound rises to 536 per tuple. At both old capacities the best three-name script costs 13,065 more than four with repair and setup. | [All leaves](../artifacts/campaign58/movement_walk.json) · [Paid work](fiftyeight/movement_walk.py) |
| `pascal-metric` | A harmless endpoint change at 27.975 precedes an interior tangent at 28.123. Two maximizing triangles merge at 30.729865251648 and the formal continuation fails enclosure beyond it through 30.75. | [Three events](../artifacts/campaign58/movement_pascal.json) · [Proof boxes](fiftyeight/movement_pascal.py) |

## Next scope

| ID | Candidate question | Control and return |
|---|---|---|
| `knots` | At 572 attack the 3,4,18 shape and origins with at most one three-gap path. Retain all other degree families. Price changes of chart during a repeated signed observation. | Compare the center matching against the old budget, require a 285/286 test and common physical lift, and perturb one transported frame keeping both separate spectra. |
| `search` | Give an all-size count of the three-hole tuples and close the four-versus-five cost after freezing the wrong first swap on double damage. | Match 47,719 and 515,007 separately. Return all physical suffixes to the determinant and one-bit disclosure test. |
| `collatz` | Classify which final intervals admit consistent drops with the first return prescribed, including starts in one and a second block. Allow an early bypass of the directory and reveal the fee horizon after a boundary. | Keep the exact $5V-1$ prefix and the failed 17 and 18 candidates. Price hits, misses, address installation and changes to the first panel. |
| `phylo-invariants` | Resolve 18 versus 19 via a minimum spend on hard-response paths, treating repeated and complementary tests separately. | Reuse the 603-address impossibility and the 81-unit conditional dual. Charge actual cache updates across a third tape edit including ties. |
| `continuation` | Test equality at 112 by following 211 through both neighbors of 0, including both displaced-date fees. | Keep both rosters, the minimal planted edit, and distinguish a refused checkpoint at the last branch from a protected last option. |
| `display` | Freeze a lagged fallback script under prepaid withdrawal, with a fee reserve and genuinely new disjoint receipts when a quiet clock is available. | Reproduce the 5,201 comparison and the fixed-date, before-order and after-order controls. |
| `temporal-actions` | Check T32 and the first compatible native cohort before deployment. Price discovery of exception ranks including adaptively grouped tests. | Retain the failed training mask, per-start rewards and the 28-bit pooled bound. |
| `smooth` | Force the next block of tied gate names and price joint first and repair decisions with all 17 labels movable. | Require both service totals, setup 48, and the original four-leaf controller. Compare against 90,228,420 compulsory steps. |
| `pascal-metric` | Find the actual enclosing optimizer just after the collision and determine the local order of lost width. | Keep the formal-graph impossibility through 30.75, all three new isolations and the older section at 16. |

## Research omissions and constraints

### Policy restrictions

None of these nine interventions required a policy omission.

### Interrupted investigations

The earlier stopped 572 searches retain their original status. All 115 narrower residual searches completed below their caps. The low-duty single-core wrapper paused on temperature readings during computation and resumed automatically. All nine panels have two fresh byte-identical receipts in the campaign verification directories, with the archived copy checked against each. Fourteen separate checks passed twice. No new display timings were started during the paced computation.

### Mathematical obstacles

An eighteen-position stock outside the excluded support might still achieve depth five. A preliminary linear relaxation retaining only 629 and 1419 in addition to the forced pair gave a residual bound about 13.88 against fourteen available positions, insufficient to extend the exact three-position exclusion. Only the exact certificates enter the claims. Feasibility at 95 after 112 or more owner edits remains unknown. The Hall representation determines higher optional deletion languages but the all-size counting recurrence for these ordered tuples is missing. Simultaneous physical repair after freezing the single-loss first step remains between four and five. The 572 trials leave every other shape, the one- and two-path palettes, the remaining three-path degree decisions and any actual common lift for a saving of 33 open. The signed price assumes a fixed hidden chart. Varying charts, general larger-word sign changes and a theory of connectedness for genuine octonion iteration are unresolved. The Pascal exclusion past the collision acts only on the continued formal width. The prescribed positive prefix gives an entrance to the sharpness interval, with no conclusion on attaining the older exact offsets, all policies or a global Collatz rate.

### Technical limitations

The low-duty single-core environment is not a quiet calibration machine. We used the archived A jobs for fitting and the separate B jobs for an out-of-fit check. Both collections had been examined previously. Thus neither the timing study nor the cohort study is prospective validation. The native search found neither T32 prefix data nor a post-T38 cohort to support the requested new check. The measured-clade code assumes public cohort ranks and paid installation of known response information. Fresh discovery and updating of those ranks remain unpriced.

### Scope deviations

The second interruption would make the last two-choice checkpoint impossible under unqualified double removal. The finite tariff retains one possible response and reports the unconditional failure separately. The directory result assumes a lookup on every request whenever installed. It leaves selective bypass and nonintegral low fees open. The smooth optimum is over the declared substitutions and repair choices, with the work floor covering the broader tied naming law. The pilot cache intervention measures the full labelled board for the two specified single-site changes and gives a retained-index comparison. It does not extrapolate physical cache savings to a new collection. The 572 search uses a shape restriction to make completion and verification compatible with the thermal budget. These questions remain in the next scope.
