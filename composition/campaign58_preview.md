# When one more measurement can replace an installed name

[Scope](campaign58_plan.md#periodic-centres-and-original-instruments) · [Dated questions and controls](fiftyeight/preview.md) · [Tests](../test_composition58_preview.py)

The reader receives a circle, a centre, a price, or a byte at a specified date. Which part of the controller must already be in place? I use complete schedules. In particular a sufficient number of different answers at each date need not suffice for a single controller serving both dates.

## 1. Sharp circular reconstruction at every length from 27

[New verifier](fiftyeight/previewlap.py) · [Interval and schedule evidence](../artifacts/campaign58/previewlap.json) · [Definitions and exchange lemma](campaign57_windowbound.md) · [Three phases](campaign57_thirdphase.md)

Use $p$ occurrences each of $E,N,D$, hence a closed lap of length $n=3p$. Record $J_i=\sum_{j=0}^{n-1}2^j d_{i+j}$, with $d=1,-1,0$ respectively. Supply the deck of all ordered length-$m$ intervals, origins hidden, multiplicities retained. For **every** $p\ge9$ the shortest sufficient $m$ for the word up to rotation is
\[
 m(p)=
 \begin{cases}
 15 & p=10,\\
 2p-4 & p\equiv0\pmod3,\\
 2p-6 & p\equiv1\pmod3,\ p\ne10,\\
 2p-5 & p\equiv2\pmod3.
 \end{cases}
\]
All cyclic velocity powers can be supplied for free without changing the answer. Retaining each letter together with its own reading decreases every threshold by one, since consecutive readings give the intervening letter and $2J_{i+1}=J_i+(2^n-1)d_i$.

### Attainment and controls

Write $p=3q+r$. Use the three gaps $(a,b,c)$ below and interchange the last two. Start the markers at block zero.

| $r$ | Gaps | First length seeing all three |
|---|---|---|
| 0 | $q-1,q,q+1$ | $2p-4$ |
| 1 | $q-1,q,q+2$ | $2p-6$ |
| 2 | $q-1,q+1,q+2$ | $2p-5$ |

Take the residue bits `010` repeated and lift triples `001`, replacing the latter by `100` at marked blocks. The preceding E and its own DNE become NEED, preserving closure and giving the same last N. The lift changes precisely at offsets zero and two. The first span across the two smallest gaps has length $3(a+b)-1$. Before then inclusion and exclusion on contributing markers uses only one- and two-point counts. Reflection preserves these and hence **all** velocity powers by the shifted difference formula of LVII. At the threshold the three markers are recognizable in order by their phase and changed lifts. This proves sharpness except at 30 letters, where [the explicit two-phase pair](../artifacts/campaign58/previewlap.json) has equal powers and equal 14-decks with a common terminal letter, yet different 15-decks. The small anomaly is real.

For clocks $1/2,-2,-1/2$ the [rotated six-term difference](campaign57_thirdphase.md#turn-the-slope-around) applies unchanged. At most six marked positions occur so clearing the periodic part costs at most 135 and leaves at least $\lceil n/6\rceil-1$ trailing empty positions after rotation. Thus the product has magnitude below $2^n-1$ for $n\ge54$ and is nonzero. Below 54 the verifier checks directly. These three controls already separate the whole single-reading supports on the three-phase pair. Clock one gives zero on every lap.

### Upper bound with arithmetic progression certificates

Use the [successor exchange proof](campaign57_windowbound.md#what-a-legal-exchange-must-preserve), including its normalization $ABCD\mapsto ADCB$ with lengths $a\le c,\ b\le d,\ c\ge d$ (local letters $a,b,c$ now mean lengths). Write $L=m-1=2p-h$, $P=a+b=p+t$, $X=c-a$, $Y=d-b$, $c=p-s$, $d=p-t+s$, $g=\gcd(P,X,Y)$. The residue period divides $g$, and $g\ge2$. The binary lift $u$ and residue parity $b_i$ satisfy $d_i=b_i+u_i-2u_{i+1}$. Each of the two kinds of mismatch of $b_i$ with $u_i$ occurs exactly $p$ times. At least two phases modulo $g$ must vary in any changed spelling, since a single partially filled phase would leave one sign count a multiple of $3p/g$ and the other unequal to every such multiple.

For $9\le p<14$, `upper_tiny` joins all $L$ pairs of positions at the two repeated starts, keeping full circular indices. It drops joins with at most one split phase or already equal up to a rotation by a multiple of $g$. It assigns remaining binary labels and periodic parities, fixing $u_0=0$ by sign reversal, and checks legality, both counts and the proposed rotation. This range needs no long-overlap premise.

For $p\ge14$ we have $L\ge3p/2$. Apply the same long-piece and interval-period arguments as LVII with 5 replaced by $h$. A changed exchange must have $c,d<3p-L$ and $t+g<h$. The periodic lift $W=(AB)^\infty$ supplies $AB,C,D$ beginning at phases $0,0,a$. Modulo $P$ its necessary equalities are
\[
 W_{i-X}=W_i\ (i\notin I),\qquad W_{i+Y}=W_i\ (i\notin J),\qquad
 I=[-h-2t,-s-t),\quad J=[-h-s,0).
\]
Dropping the starts in $J$ from the $Y$-cycles must leave at least $g+2$ components, since otherwise a global period remains or two phases cannot split. Thus
\[
 2\le g\le h-2,\qquad g+2-h\le s\le t/2,\qquad t\le h-g-1.
\]
At $t=0$ each phase's counts triple those of $W$. Indeed the first $-s$ extra letters of $C$ replace exactly the $-s$ omitted letters starting at $Y$ by the second equality. So $3\mid p$ and $h=5$. The even case is [LVII's central case](campaign57_windowbound.md#the-central-case-t0). For odd $p$ only $g=3,s=0$ remains. The two varying columns have the same residue bit by the two mismatch counts. Each has only the same two possible boundaries in $Y$-cycle order, so the columns agree or are complements. Complementarity violates one of the one-sided lift inequalities. Equal columns would need $p/2$ mismatches each, impossible.

For $t\ne0$, $g\mid3p$ and $g\mid p+t$ force $g\in\{2,3\}$ in the displayed ranges (if $g=4,5$ then $g\mid t$). Let $e_i=W_{i-X}-W_i$, $f_i=W_{i+Y}-W_i$. Since $-X\equiv Y+3t\bmod P$, commuting the differences yields
\[
 e_i-f_i=e_{i+Y}-f_{i-X}.
\]
A nonzero left side forces $Y$ congruent to
$y\in(I\cup(J-3t))-(I\cup J)$. If $e=f$, the lift has period $\gcd(P,3t)\le18$. Then the common differences must vanish unless $I\cap J$ contains a full such residue class. Small cases allow this exception. At $p\ge180$ an interval of at most 12 consecutive positions cannot contain a whole class. A vanishing difference makes the exchange trivial.

Here are the finite certificates used by `classification`.

* For $14\le p<180$ enumerate the displayed ranges and each feasible $Y$, excluding global periods and applying the preceding difference test. Join the required equalities. Read the resulting components in the full tour, including the final segment starting at $a$.
* For $p\ge180$ put $x=y+3t$, $v=\gcd(x,y)$ and $D=\operatorname{lcm}(v,6)$. The finite ranges above give $|x|,|y|\le32$, $D\le18$ for admissible shifts ($v\mid3t$, $t=-5$ would need even $p$ and even $P$ for $g=2$, and is out of range for $g=3$). The holes are contained in $[-24,24)$. The only possible representatives are $Y=y$ or $P+y$. Substitution gives inequalities with constant signs from 180 onward. The gcd and divisibility conditions repeat modulo $D$. Check each representative at $180\le p<180+D$.
* For each signed step pair the verifier exhibits a path from 0 to $v$ within $[-32,32]$ using the two undirected steps. Thus in $[57,P-57]$ the connected strands before attachment to the seam are exactly the residue classes modulo $v$ if paths may use the 32 padding places on either side. Each such path is present. Every edge incident on the complement of this middle interval is unchanged on increasing $p$ by $D$, identifying central vertices by residue modulo $v$ and measuring seam positions from the same end. Consequently the entire partition is stable under that insertion. Every run endpoint is within 56 of the seam. Component counts on each phase therefore vary affinely on the progression. First-occurrence order is stable, since any crossing of the middle sees all of its strands.
* With fewer than two varying phases the exchange fails. With two phases modulo two, each must have a subset of components of total size $p$. In each remaining three-phase case the verifier checks that two consecutive phases vary through exactly two aligned pairs of components, with the third phase constant. Both varying phases must participate in the same mismatch sign (the constant phase supplies a whole $p$). As in the central case their lift columns must agree. Each then needs a subset of size $p/2$. For every subset at one of the necessary phases `check` rules out equality on the entire progression by the constant and increment of this affine difference. At finite sizes it checks the actual counts.

This exhausts the exchanges, without needing any equality of the extra power data in the upper argument.

### A chronological price for both the origin and the order

Reveal just the residue phase first, and promise the two displayed three-marker orbits. There are $2p$ distinct rooted candidates. An arbitrary fixed-length index costs $\lceil\log_2(2p)\rceil$ bits. If one must use actual lift bits, offsets 0 and 2 give complementary membership tests on each block and offset 1 gives no information.

**Fixed addresses.** The optimum is $p-\lfloor p/k\rfloor$, with $k=3$ at $r=0$ and $k=4$ otherwise, except $p=10$ where it is nine. Interchanging consecutive gaps realizes two candidate sets differing at just two blocks separated by any positive difference of gaps. Thus omitted addresses have circular separation at least $k$. Omit $0,k,\ldots,(\lfloor p/k\rfloor-1)k$. Two visible markers leave at most two choices separated by less than $k$. With a single visible marker the next and previous markers each have at most one possible omitted position because the three gaps have spread below $k$. Three omitted markers would require two of the distinct gaps divisible by $k$, impossible. Here seeing a pair fixes which gap or complementary gap it is since every gap is strictly below half a period. At $p=10$ that premise fails and all two-address omissions collide, verified by the five relative displacements. A single omission always works by counting.

**One pass with adaptive probes.** In increasing address order the exact worst bill is
\[
 \left\lceil\frac{p+5}{3}\right\rceil .
\]
An initial run of $q-1$ misses leaves at least $2p-6(q-1)$ live candidates since only six contain any address. Taking the binary depth of that remainder gives the lower bound. Read the first $q-1$ blocks. On a hit, both remaining markers are later. Test the first two possible positions of the next marker, deducing the third by elimination. One further test gives the order. The last query is later because the last marker is at distance at least $a+b$.

On no hit the first marker is at $i\ge q-1$ and the wrap gap exceeds $i$. Enumerate that gap, $i$ and the two orders of the remaining gaps. This gives respectively 6, 8, 10 candidates, handled by the archived increasing decision trees in 3, 3, 4 more queries. For $q\ge7$ the three positions lie in disjoint ordered ranges $q+[-1,1]$, $2q+[-2,3]$, $3q+[-3,1]$. Their offsets are independent of $q$ by the enumeration rule. The trees for $q=7$ transfer by translation on each range. Smaller sizes are checked directly. The root is therefore recovered on the very same schedule that learns the orientation.

## 2. A simultaneous switch law on an infinite progression

[Schedule and full words](fiftyeight/previewmirror.py) · [Evidence](../artifacts/campaign58/previewmirror.json) · [Earlier finite exclusions](campaign57_markcarry.md) · [Extra bit](campaign57_marktails.md)

For every $k\ge5$ a single physical choice of marks gives degree **at most $k-3$ in each direction** on the raw fractional grid. The same choice, with the integer parity also read, has forward degree at most $k-2$ and inverse degree at most $k-3$ on legal reports. When $k\equiv1\bmod4$, both raw bounds are exact and so is the paid forward bound. Thus the optimal maximum of the two degrees on this progression is $k-3$ without payment and $k-2$ with payment. The latter objective includes the cost of computing every reported bit. Asking for the paid inverse alone gives a different quantity.

Here is a short proof. Use the actual signed integer weights in the [complete mark menu](campaign57_marktails.md#why-entire-subtrees-can-be-rejected), low input first. Start with $w_0\equiv1\bmod8$ and $w_1\equiv1\bmod4$. They exist by the [projected menu](campaign57_markcarry.md#a-bounded-periodic-initial-test) or directly by the trace recurrence. For each later $i$ choose the sign so
\[
 S_i=\sum_{j\le i}2^jw_j\equiv 2^{i+1}-1\pmod{2^{i+2}}.
\]
At $i=1$ the first two weights give 3 modulo eight. At each subsequent step the new term is odd after division by $2^i$, and switching its sign toggles exactly the unconstrained bit $i+1$. Thus on the full grid $F(\bar x)=\overline{F(x)}$. The triangular inverse has the same symmetry. This is a joint condition on **one** schedule.

Write the output at position $h$ as $x_h+C_h(x_{<h})$ over $\mathbb F_2$. Both forward and inverse have zero carry for $h<3$. At $h=3$ the carry is linear, since binary weights agree modulo eight. For either transformation the first difference of $C_h$ in its last variable is $C_{h-1}$ plus a constant. Forward this follows by adding $2^{h-1}w_{h-1}$. In the inverse the lower inputs through $h-2$ are unchanged and $x_{h-1}$ toggles, giving exactly the preceding inverse carry on that lower output. An extra reported bit at $h=k$ obeys the same forward rule.

Inductively terms containing the last variable have degree at most $h-2$. Among terms of larger degree only the product of **all** the other $h-1$ variables could remain. Under simultaneous complementation its difference would have a nonzero part of degree $h-2$. Lower terms have differences of degree at most $h-3$ and cannot cancel it. The actual complement difference of the carry is constant by $S_{k-1}$, so that product is absent. This also applies at $h=k$ to the extra bit. Inverting may ignore it. The [first additional one](campaign55_returndigits.md#why-the-binary-inverse-needs-carries) in $w_0$ when $k\equiv1\bmod4$ forces degree at least $k-3$ in each raw direction. Its forward proof applies also on the extra bit, using the available input positions through $k-1$, giving $k-2$. Complete literal marks, direct transformations and small paid inverse tests are archived. This argument leaves the [19 and 20 gaps](campaign57_markcarry.md#further-full-length-choices) open.

### The predicted full-power fibre

The prediction at **181** holds. The [two-ended integer quotient recurrence](campaign56_powerfibres.md#counting-without-enumerating-the-words) gives
$8774693459003735089723124540420762716777960061222$
unordered distinct pairs after subtracting the diagonal. The archive retains a pair of full 725-departure paths, including their common last chord $-724$, literal winding differences, and a one-slip control. Its first powers agree and its second powers differ. Here second means evaluating the very same marked departures at $z^2$ in place of $z=(1+i\sqrt{15})/4$. The check advances integer real and $i\sqrt{15}$ coordinates twice per step and uses a common scale $4^{2k}$. This establishes separation for the tested pair. It leaves open whether every pair at this length separates.

Randomize between those two **complete** words with equal mass. Write $a,b$ for their first complex vectors in the common integer scaling. Expected first power is still the measured value, whereas the power of the mean loses $\|a-b\|^2/4>0$. No one physical word can realize both expectations. The arithmetic loss in the evidence uses integer coefficients of $1,\sqrt{15}$. No mixture of locally switched segments is used.

## 3. Joint decoding versus a first answer due now

[Archive](../artifacts/campaign58/previewbook.json) · [Projection certificates](fiftyeight/previewbook.py) · [LVII's physical construction](campaign57_aheadsplit.md)

Take the same 92-letter graph $H$ and two independent centres. The sender sees both letters and neither centre. A joint report lets the receiver determine both letters with both centres. Require that a finer report additionally let the receiver determine the first letter with the first centre alone. Count **distinct histories**, with each fine message mapping to one joint message. Write $J$ and $M$ for the two counts. A sender using a new unrelated code when the deadline changes is a different contract.

Every such controller satisfies
\[
 \boxed{29J+11M\ge57456,\qquad M\ge1437.}
\]
Consequently the optimal immediate budget of **1,437 admits no saving at all by merging whole messages**, even after the second centre arrives. This is sharp by retaining all the messages of an optimal immediate solution. Conversely **any** joint code at 1,430 needs at least **1,454** fine histories. Thus the separate optima cannot be reached by nested tables even if the 1,430 ceiling on joint decoding improves. This addresses the deadline comparison without assuming the invalid product bound on arbitrary joint classes. The absolute joint minimum remains open.

### Charge proof

Use the [one-letter integer dual](campaign55_turnboard.md) of mass 189 and independent allowance five. Write $d_x$ for the weight of $x$. Give each word one fine name. Duplicate encodings of a word may be discarded, dropping unused names if necessary. Let $k_x$ count the fine names containing first letter $x$. Each needs independent first support. At fixed $x$, the second letters in each such name are independent and together cover the alphabet, so $k_x\ge38$ and $\sum d_xk_x\le5M$. This also proves the immediate lower bound.

In each fine name, at each first letter $x$ let $h_x$ be the mass of its second letters. Score it by $d_x f(h_x)$, where $f(h)=\min(3,\max(0,h-1))$. For each $x$ across all names the masses sum to 189, with at most 37 occurrences of five. Thus the score is at least $\sum d_x(152-k_x)\ge28728-5M$. Coalescing fine names inside a joint name can only increase the score since $f$ is superadditive on totals at most five.

Now take one joint name. Conflicting first letters have disjoint, jointly independent second supports, hence their two $h$ values sum to at most five. On positive first weights retain only vertices with $h\ge2$. The induced graph is triangle-free, vertices with $h\ge3$ are independent and those with $h\ge4$ are isolated. In a bipartite graph the score is at most 15. Indeed $f(h)/3$ gives fractional choices summing to at most one on every edge. With a uniform number $t$ select vertices on one side if $t\le f(h)/3$, and on the other if $t>1-f(h)/3$. This independent set has expected mass one third of the score.

Even without bipartiteness the score is at most 16. Let $c$ be the total first weight with $h\ge4$. For $c=0$ the [earlier exact enumeration](../artifacts/campaign57/aheadsplit.json) excludes triangle-free sets of weight 12 through 14. A minimal subset crossing 12 cannot weigh 15 or more, since then every member would weigh at least four and any three would form a triangle. For $c>0$ the new recursion enumerates every possible independent set of such isolates and rules out remaining triangle-free mass above $2(5-c)+1$ in their common non-neighbourhood. On adjoining a vertex it excludes just vertices completing a triangle with that vertex and one already present. The numbers of isolate sets examined at weights one through five are 33, 188, 415, 676 and 634. Among the remaining vertices those with $h\ge3$ have weight at most $5-c$. Therefore the total score is at most $3c+2(5-c)+1+(5-c)=16$.

A nonbipartite projection takes at least three fine names. There are at most $(M-J)/2$ such joint names. Comparing $15J+(M-J)/2$ with the lower score proves the inequality.

### Exact refinements of the physical table in either order

For the specific 1,430 table, intersecting each joint class with a colour partition on the requested first coordinate is sufficient and necessary. The other coordinate can still be decoded by the original joint rule. At each projection the verifier matches a clique with a partition of the same size, returning both witnesses whenever a split is needed.

| First coordinate requested | One | Two | Three | Four | Total fine messages |
|---|---:|---:|---:|---:|---:|
| Original | 1,239 | 158 | 20 | 13 | **1,667** |
| Reversed | 1,241 | 154 | 21 | 14 | **1,668** |

The archive gives the complete integer frontier when at most $b$ joint classes may wait for both centres. Remove the $b$ largest savings from these totals, where a class requiring $j$ parts saves $j-1$. The physical table already covers all 8,464 words and the original centre lists. The [704-name increasing-path problem](campaign56_stepshift.md) has different legal continuations and gets no lower bound from this calculation.

## 4. A very small seam can keep a 39th name alive

[Physical four windows](campaign57_turnglue.md) · [Retained pairs and cliques](../artifacts/campaign58/previewseam.json) · [Reduction](fiftyeight/previewseam.py)

Use the original 625-site chronology and conflicts through **all** earlier centres, restricting the destinations to the same 288 sites. This includes the shifted southeastern window with its one deleted test point. Preserve just the following 14 inherited pairs, releasing every other site. Site IDs start at zero.

| Window | Pairs |
|---|---|
| 0 | (179,305), (182,557), (234,467), (181,468), (137,469), (299,470), (183,558), (180,559), (178,560) |
| 3 | (292,364), (236,535), (167,536), (179,537), (301,363) |

These use **27** sites because 179 occurs twice. With **261 releases** at those specified locations the exact price is still **39**. All equalities outside the table can be discarded. Thus even a very large number of releases can be useless when placed at the wrong sites.

Here is the obstruction. The archive lists two families of 38 disjoint nonempty groups, one family in each window. Within either family any two groups have at least one conflict between them. The only nonsingletons are precisely the pairs in the table. At width 38 every family must occupy the entire palette. Site 177 is adjacent to 37 groups of each family. It must take the colour of the group containing 466 in window zero and the colour of the group containing 454 in window three. But 454 conflicts with 466. None of these three sites needs any inherited equality. Thus **releasing the whole old local obstruction** $\{177,454,466\}$ does not remove its effect. The [old 39-colour placement](fiftyseven/turnglue.py) already respects all 14 pairs and every physical conflict.

The two 38-group certificates were obtained by dropping site 177, then trying to remove each remaining site in increasing order while preserving both obstructions. Singleton witnesses need no equality. The article claims sufficiency of this list, leaving its minimality open. All release sets avoiding these 27 sites inherit the lower bound. In particular with 177 and 206 released and up to 259 more chosen outside the retained set the same 39-name table is optimal. The exact free-placement minimum after four releases remains open.

## 5. From a common instruction to a common reader

[Total traffic and witnesses](../artifacts/campaign58/previeworder.json) · [Physical replay](fiftyeight/previeworder.py) · [Joint order optimization](fiftyeight/_previeworder.cpp) · [Previous controller](campaign57_jointorders.md)

At nine steps, require the menu choice **and its initial permutation** before learning whether the answer should be based or free. Charge both requests on every one of the 1,680 inputs, giving each the same weight. Use the same four public **based** menus for all comparisons. From the count table choose the first menu hitting every requirement of both readings. This assigns 1,194, 307, 82 and 97 walks. The choice of keeping a prefix or replacing once at fee $P$ may still depend on the mode, after learning it but before reading any rays. Preserving the same panels and assignments in the two separate-order controls isolates the price of the common order. The free controller here has different menus from LVII's free-only trial.

| $P$ | Separate based | Separate free | One order for the two runs | Cost of agreement |
|---:|---:|---:|---:|---:|
| 0 | 58,624 | 45,972 | 104,596 | 0 |
| 32 | 80,126 | 56,025 | 136,209 | 58 |
| $201/4$ | $169523/2$ | 58,953 | 143,943 | $457/2$ |
| 58 | 86,183 | 59,721 | 146,107 | 203 |
| 90 | 89,086 | 60,793 | 150,059 | 180 |
| No useful revision | 89,658 | 60,889 | 150,764 | 217 |

**Every positive fee forces a loss.** The gap is largest at $P=201/4$, where it actually exceeds the no-replacement loss. This is an obstruction over *all* ties. A policy just comparing the two recorded optimizing permutations would give no such lower bound.

Use the [signed prefix price](campaign57_jointorders.md), retaining the two copies against one reported loss. The charge includes 18 common header, message and status bits per input, seven per addressed live site and the literal projected word cost. For each menu, prefix set $S$ and last site $x\in S$, charge exactly the tables resolved by $S$ yet still unresolved by $S\setminus\{x\}$. Monotonicity makes this independent of all previous ordering. For each such table pay the smaller of the exact prefix bill and the best post-disclosure installation plus $P$ per served input. The latter minimum uses the inclusion-minimal hitting sets of the actual face demands on 24 inner sites, retaining at most twelve sites. For the common-order test sum both transition charges **before** minimizing over $x$. This gives the complete subset recurrence with base zero at the empty set.

The lower envelope is concave piecewise affine. Optimize at zero and 1,024 (above every useful price), then at each intersection of adjacent candidate lines until their value there agrees with the optimum. A missing line below either segment would improve one endpoint of it. Explicitly break a tie in favour of fewer changes. The archive records the resulting orders and the contribution of every menu. It replays literal ray restrictions on the active orders, including cyclic cancellation in the free mode. The difference between the two optimum bills is affine between successive breaks of the three envelopes. Across the 144 tested prices including all those breaks only zero gives equality. Slopes vanish beyond 1,024.

### An index with losses at 18 and 21 steps

At 18 steps the half allowance 75 admits [three menus of 74](campaign57_threefold.md), with two impossible. At 21 steps the half allowance 108 needs [four](campaign57_sevenbank.md) and even at 109 three fail. The [based](campaign57_coreprice.md) and [free](campaign57_freeprice.md) thresholds are both exactly 110 for three, with the same three sufficing before the mode is learned. Their individual compulsory-site proofs give the exact price $110(e+1)$ under $e$ reported physical copy losses. With 74 at eighteen the same multiplication is an upper bound. These rely on the original tests of bounded faces with the physical count tables.

Now require the receiver to recover the transmitted **menu index itself** before using any site. Permit $a$ reported losses and $b$ substitutions in that binary message, independently of copy losses. Write $d=1+a+2b$. At all three settings (three, four, or three menus again) the sharp message length is the **same**
\[
                         \left\lceil3d/2\right\rceil.
\]
Indeed distance $d$ between distinct indices is necessary and sufficient. If the differing set has at most $a+2b$ positions, erase up to $a$ and split the rest among the two possible corruptions. For any three distinct transmitted messages the sum of the three distances is at most twice the length. Conversely take four rows $00,01,10,11$. Use the three cuts given by the two individual bits and their XOR. Each pair differs on exactly two. Repeat each cut $d/2$ times for even $d$. For odd $d$ use $(d-1)/2$ copies and one more of each of the first two cuts. The receiver decodes before taking its readings and one can delete the fourth row when unnecessary. In particular the 109 to 110 jump removes a whole index yet never reduces this binary price, even with arbitrarily many announced bit erasures. Allowing an ambiguous decoded index would be a different channel.

### The hexagon with a small increase in area

Apply the [LVII area and boundary inequality](campaign57_hexrange.md#an-area-and-boundary-inequality) to the same translate problem with arbitrary measurable menus. If six menus suffice with largest area $6+\eta$, then
\[
                        \eta\ge 1/720.
\]
Indeed the total left side before subtracting $36\eta$ is at least 24, and at least one menu serving the centre incurs the deficit $1/20$. This argument applies for $\eta\le1/100$ and larger values already satisfy the bound.

For integral centres in $hH$ improve the covering dilation to $d=2/(3h)$. In the three zero-sum coordinates scaled by $h$, round down and put missing units at the largest fractions. With one missing unit the largest fraction is at least $1/3$ and every remaining fraction is at most $1/2$. With two missing units apply the complementary argument. Bounds $[-h,h]$ are respected. Hence the maximum error is at most $2/3$ before rescaling. By the [nearest-centre contraction](campaign57_hexrange.md#passing-to-all-centers-and-back-to-the-lattice), six menus of area six on the normalized grid would give six continuum menus at most $6(1+d)^2$. Thus **seven are necessary and sufficient for all $h\ge5761$**, since $36\cdot6(2d+d^2)=288/h+96/h^2<1/20$ there. The upper construction keeps the original integer thresholds. Smaller exact grid results and the distinction between whole translates and actual walks remain in force.

## 6. One visible byte, hidden rivals and pending changes

[Unrestricted line recurrence](fiftyeight/previewprice.py) · [Line trace](../artifacts/campaign58/previewprice.json) · [Physical streams](fiftyeight/previewphase.py) · [All integer budgets on the examples](../artifacts/campaign58/previewphase.json)

Use the [mixed stream of LVII](campaign57_zerofour.md). Both parties have the same predictor and public length. Offline can use any contiguous one-, two- or four-byte record. At preview $d$ the online encoder sees at most $1+d$ bytes before its decision. Charge actual body lengths including width tags. The following intervals are on excess over each chart's own offline optimum, without revisions.

| Chart | Zero extra bytes | One extra byte |
|---|---:|---:|
| Line | $[201/28,29/4]$ | $[147/40,369/100]$ |
| Square | $[651/88,15/2]$ | **$18/5$** |

The new line ceiling cuts the unresolved interval from $1/40$ to $3/200$. It permits refusing all pairs beginning on a positive byte. The ranking still reverses, by at least $13/88$ per byte in one direction and $3/40$ in the other. Retain the [prior four lower certificates](campaign57_zerofour.md#hidden-comparator-states-strengthen-all-four-bounds), including the exact hidden-state prices on the $000x$ subgames. The sublinear-change comparison continues by [same-action replay](campaign57_pending.md#3-what-one-change-can-be-worth-conditionally).

### A longer recurrent inequality on the line

Split at positive endpoints and use the [strengthened comparator](campaign57_zerofour.md#a-stronger-comparator-that-can-stop-at-every-nonzero-byte) including its fictitious singleton and $00x$ records. The comparator can simulate any real parse across the cuts by replacing crossing records at no greater cost while preserving end states. At each piece $0^t x$ use the same 55 endpoint classes and common allowance vectors, one coordinate per hidden rival state. Minimize over a legal encoder action by taking the union of attainable upper sets. Require all next letters by intersection, using componentwise maxima of vectors of different sets. Compose a rival piece by maximizing the next allowance minus the rival transition price over rival end states. This keeps the rival unobserved, even when two choices have the same current bill.

Subtract $369(t+1)/100$ for each piece, working in hundredths. The [native recurrence](fiftyseven/_runupper.hpp) compares all four required zero-prefix transition matrices to find a repeat. It then tests actual inclusion on the controller after one whole extra period of zeros, with the discount and rival increment both charged. Monotonicity then controls all longer runs. All 30 outer steps close this internal comparison in two passes. No pruning of competing strategies or replacement by a uniform tail was used.

Write $F$ for prepending one arbitrary piece and $U_0$ for the scalar zero terminal bank. At layers 18 and 30 the scalar offsets are compared along with **every surviving vector**. The calculated inclusion says every allowance at 18 is still attainable at 30. Starting with an allowance at 18, the witness gives a 12-piece policy returning to an allowance in the layer-18 bank, up to slack. Repeat. All partial pieces and bounded terminal layers have bounded excess after the subtraction by the zero-prefix comparison. A final unterminated zero run can always be given a fictitious positive endpoint with the [bounded last correction](campaign57_zerofour.md#two-checks-of-a-recurrent-inequality). This proves the claimed limiting ceiling without assuming convergence from the scalar offsets.

### The exact square price from a known four-cycle

[Six periodic certificates](../artifacts/campaign58/previewsquare.json) · [Verifier](fiftyeight/previewsquare.py)

**On arbitrary byte streams the square has exact limiting excess $18/5$ at one-byte preview.** This closes the whole gap of $9/40$ and, by the flush argument below, also settles this game with arbitrary pending-change budgets. The [alternating zero-pair policy](campaign57_zerofour.md#why-the-square-benefits-from-preview) already gives that upper bound without ever pairing from a positive start. Thus forbidding such pairs leaves the square's unrestricted limit unchanged.

For a matching lower bound let the **entire positive subsequence be known**. Repeat
\[
 17,\ 19,\ 23,\ 19.
\]
At each step the adversary takes the next positive $x$ and writes $000x$. It may append the next positive $y$ and use it up. It then begins a new piece. All decisions about which positive comes next are public. Only the **gaps** are unknown. Even granting a free bit about the current gap before the action at byte two, or the next unconsumed byte if that action skips over byte two, leaves the price intact. If a pair entered from the previous piece, this bit is already available at the first new decision.

Move that bit to the first byte instead. This means disclosure before the first action starting in the piece, including when its first zero has been consumed by a preceding pair. The price on this same language drops to **$44/13$**, a saving of $14/65$ bits per byte. Here and below a gap notice conveys information only. The one-byte preview limit on affordable record widths stays in force.

| Gap law and disclosure | Price per byte | Equal layers in the adjusted game |
|---|---:|---:|
| Either length, ordinary preview | $18/5$ | 4, 5 |
| Either length, notice at byte two | $18/5$ | 4, 5 |
| Either length, notice at byte one | $44/13$ | 6, 9 |
| Always four bytes | $53/16$ | 5, 9 |
| Always five, first $x$ either 17 or 23 | $3$ | 1, 2 |
| Always five, first $x$ equal to 19 | $33/10$ | 2, 4 |

For the fixed five-byte rows allow the indicated public starting phase of the cycle. All the upper bounds there are relative to the language's **true** offline price up to a bounded initial discrepancy. In either fixed length the limit is taken through whole pieces.

**Offline.** Charge four to each positive and one to the last zero before each $x$. A singleton pays its charge. A pair or quartet contains at most one charged zero. With at most one positive the record's minimum price of five suffices. With two positives the value is at least $17\cdot256+17$, so even a pair cannot cost less than the nine charged bits. Three positives in four bytes are impossible. This bounds every offline parse from below. Conversely emit a quartet followed by a singleton when $y$ is present, using the labels $7,8,9,8$ cyclically. At initial 17 the square always predicts the next label after the first update. This costs five per quartet and four per singleton with three extra bits on the first quartet. A rotated start uses the corresponding rotation of the label cycle. After at most two records it is on the orbit, so the discrepancy is at most six.

**Online.** Write $U_p,V_p$ for the continuation vectors on all 24 online states in phase $p$. At $V$ the first zero of the new piece has been consumed and paid for by a pair crossing from the preceding piece. The full offline and length charges of this new piece are still due. All minima and maxima below are componentwise. Write $P_w(z)T$ for minimizing the sum of the actual price of a width-$w$ action on value $z$ and the new state's entry of $T$, including every label and literal. At trial slope $s$ put
\[
 R=U_{p+1}-5-4s,\quad T=U_{p+2}-9-5s,\quad
 Y=\min(P_1(y)T,\ P_2(256y)(V_{p+2}-9-5s)).
\]
Indices are modulo four. Let $H_i$ denote starting on $x$ with the absence ($i=0$) or presence ($i=1$) of $y$ known. The two exact vectors are
\[
 H_0=\min(P_1(x)R,\ P_2(256x)(V_{p+1}-5-4s)),\qquad
 H_1=\min(P_1(x)Y,\ P_2(256x+y)T).
\]
In particular all three possible positive-start pairs are present.

For the early notices, working backwards from $x$, put
\[
 Z_i=\min(P_2(x)R_i,\ P_1(0)H_i),\quad (R_0,R_1)=(R,Y),\qquad
 B(H,Z)=\min(P_1(0)Z,\ P_2(0)H),\qquad Q_i=B(H_i,Z_i).
\]
These are the last-zero and last-two-zero costs. At byte two set $V'_p=\max_i Q_i$ and $U'_p=B(\max_i Z_i,V'_p)$. The first action is committed before the bit. At byte one $V'_p$ stays the same and $U'_p=\max_i B(Z_i,Q_i)$. A fixed length simply picks its $i$ throughout. For ordinary preview take $H=\max_i H_i$ and $Z=\min(P_2(x)\max(R,Y),P_1(0)H)$. The encoder sees $x$ when it decides on $0x$, and only learns $y$ after that decision. Then $V'_p=B(H,Z)$ and $U'_p=B(Z,V'_p)$.

Starting at all zeros the verifier finds the displayed exact repeats in every vector entry, using integer multiples of the trial denominator. Both incoming boundary states and all four phases are included except that the fixed five-byte trials stay on one phase parity. A repeat suffices for arbitrary lengths. In fact the componentwise maximum around the cycle is a lower potential since the monotone step sends it to at least itself. Its minimum is an upper potential by the reverse argument. Use the corresponding one-piece maximizers or minimizers and telescope the adjusted payments. For a known public length, keep choosing either piece while at least 17 bytes remain. The final 12 to 16 bytes always admit a completion by fours and fives. Its real cost changes the bound by a constant, including a possible crossing of its first zero. This argument also handles the last cut on the fixed-length controls by reserving a complete final piece. Consequently the restrictions to whole physical streams and to the public length do not weaken the lower proof. The independent test reconstructs the byte-two fixed point directly from bit strings and arbitrary parses of each disclosed suffix.

The four- and five-byte laws are both strictly easier than their mixture. The controlling choice concerns **when** to consume a known symbol. No hidden change of predictor, unseen positive value or delayed price modification is needed.

**Transfer control on the line.** Repeat labels $1,2,\ldots,9,8,\ldots,2$ and take their actual byte values. Every label after the initial one is predicted. The same charge proof works since even the smallest two adjacent positives have value at least $2\cdot256+2$. With ordinary preview at trial $18/5$, after 16 pieces **all** entries are between $-57$ and $-18$ in fifths of a bit on the 16-state line. Repeat this policy from whichever phase and boundary state occurs, reserving a bounded suffix. Each 16-piece group has at most 80 bytes, so this particular language costs at most $18/5-18/400=711/200$. It cannot explain the unrestricted line lower bound. The square orbit therefore singles out a genuine difference between the two charts.


### Why unlimited pending changes leave this optimum intact

Use the [LVII flush and replacement contract](campaign57_pending.md#3-what-one-change-can-be-worth-conditionally). At ordinary one-byte preview the square's unrestricted limit is **$18/5$ for every sequence of integer change budgets and every nonnegative fee**, even with unlimited free changes. The same choice of the known cycle gives the lower bound. Posted early notices and simultaneous editing are a separate problem.

The point is that the trial at byte two attains the full lower bound, even though its controller has an earlier notice. Simulate an ordinary editor by this earlier-notice controller, writing the editor's eventual labels without any changes. The width lemma of LVII applies throughout, so every final record still has width one or two. To see the required causality, look immediately before the editor first learns whether $y$ is present. With ordinary preview at least three source zeros have been consumed. The action on the first zero of the piece, including the possibility of a crossing from the previous positive, is already fixed.

* If the first zero is alone or covered by an incoming crossing, at least two more zeros have been consumed. Their records cost at least nine together, even if a final pair includes $x$. Hence all earlier records through that first zero have already been emitted completely.
* Otherwise the initial $00$ pair costs at least nine and the record on the third zero costs at least five. At most seven total bits remain pending. Hence at least seven bits of the first pair are fixed. These fix the width and the literal or exact label, including all three choice bits in the longest header. Since the source pair is known, the remaining correction is fixed as well. The verifier checks the actual code prefixes for all nine predictions, eight phases and ten actions.

This proves that all records through the first zero agree on any two continuations of the same history differing first at this gap. It covers a record ending on the last positive of the previous piece too. In particular crossing from that positive need not be decided using this gap. The simulator can therefore commit on the first zero if necessary, then use its free notice for all later actions in the piece. Even when a pair skips the second address, the notice is available before the next decision. Iterate at every gap. This constructs a legal earlier-notice policy with the same final body bill on the restricted language. A nonnegative edit fee can only increase the editor's bill. The unrestricted alternating policy never edits, giving the reverse bound. The proof uses immediate flushing of every complete byte. Allowing a rewrite of emitted bits would remove the key premise.


### What changes when a positive byte may start a pair?

The forecast about positive starts requires care. On any stream with every byte at least 87 each one-, two- or four-byte optimum is a literal at cost 10, 19 or 35. The code checks the minimum possible value of each width at the cutoff under all nine predictions. Larger values only increase signed correction costs. For $n$ such bytes and at most $B$ positive-start pairs, the exact unrestricted offline bill and one-byte-preview online bill in this experiment are
\[
 10n-5\lfloor n/4\rfloor-[n\bmod4\ge2],
 \qquad 10n-\min(B,\lfloor n/2\rfloor).
\]
Replacing a quartet with two pairs loses three bits. Disjoint pairs at the start attain the second formula even without future knowledge. Thus forbidding positive starts raises the limiting excess on this language from $3/4$ to $5/4$. Pending edits cannot make a quadruple available at this preview when each complete output byte is immediately flushed, by the [physical width argument](campaign57_pending.md#3-what-one-change-can-be-worth-conditionally). The strict effect on this language disappears at the unrestricted square limit. The unrestricted line comparison remains open.

### A paid restart, an integer budget and the two delayed endings

Carry the [four positive-density laws](campaign57_pending.md#1-four-uninterrupted-positive-density-experiments). On $m$ uninterrupted forks with at most $B$ edits and fee $p$ their exact prices are $mg-\min(B,m)(g-p)_+$, $g=3$ on the line and $2$ on the square, in either grammar. For successive locked two-byte checkpoints with **actual** phase carry, arbitrary pairs and predictor reset, the prices remain $9m$ mixed or $3m-\delta(r)[B>0]\min(1,(3-p)_+)$ single, where $\delta$ is one only on the square at phases six and seven. In particular with one reported price and independent checkpoint phases a calendar comparison can disagree even in its leading term.

Now put all these operations on one explicitly framed stream to test the mechanism. Use the same sharp predictor restart examples and the two families of old delayed endings. Here are the physical prefix prices including **one flag bit** at the cut. Forbid a record spanning this flag.

| Grammar | Before flag | After flag | Keep | Restart | Phases admitting the last edit |
|---|---|---|---:|---:|---|
| Line single | 3,7 | 4,5 | 24 | 18 | 0–5 |
| Square single | 11,23 | 3,2 | 25 | 19 | 3–6 |
| Line mixed | 3,7 | 4,5 | 28 | 22 | 0,3,4,5,6,7 |
| Square mixed | 2,2,5 | 3,2 | 32 | 26 | 0,1,6,7 |
| Square single, pilot | 11,23 | 3,2 | 25 | 19 | 0,1,2,7 |

After this public prefix insert $n$ copies of 255 in the mixed trials, using singles and optional pairs within this strip. There is no strip in single mode. Use a public mandatory predictor checkpoint at the entrance to the final family. Its state is START. There is **no padding** and all prior bits remain present. The reset flag in the prefix writes one actual bit whether or not a reset is taken. Fees are accounting prices, separate from the emitted bits. Each optional reset, positive pair in the strip and actual edit spends one token. All comparisons retain the full original grammar within the last family. The width restriction on the strip is an intervention.

For the interrupted family take the original five-byte head with $k$ repetitions of 255 and either LIV suffix, $k\ge4$ with $4\mid k$ in mixed mode. For the pilot take its one-byte head and $k\ge3$ copies of 23. Let $d$ be the preview on this last segment, at least three in mixed mode. Decisions before this segment cannot see its ending. The price below is the physical prefix including the strip, all fees and worst additional bits above the corresponding optimal body of the final segment. All initial data through the strip are public. The ending is adversarial.

For a reset choice $z\in\{0,1\}$ and $0\le j\le\lfloor n/2\rfloor$ strip pairs with $z+j\le B$ put
\[
 T=L_z+10n-j,\qquad
 I=[T\bmod8\ \text{in the listed phases}]\,[z+j<B].
\]
With fees $u,c,p$ for reset, pair and edit respectively the exact price is the minimum over these integers of
\[
 T+uz+cj+
 \begin{cases}
 0& d>k,\\
 1-I(1-p)_+ & d=k,\\
 1& d<k .
 \end{cases}
\]
Indeed at fixed $z$ a shortest path charges every literal, label, width and flag. For the high strip literals attain the floor. The terminal checkpoint resets the predictor only. A dearer prefix changing the phase by any amount costs at least one full bit while the last gain is at most one. Thus shortest prefixes suffice for the **value**. Given that phase the [last-date proof](campaign57_pending.md#4-the-last-useful-date-on-both-liv-endings) applies. The panel recomputes the two distinct optimal heads, their common fixed bits, the first locked byte and the provisional continuation on the actual endings. The forward budget table uses half-bit units and gives minimizing decisions among the shortest prefixes. Equal prices can admit additional longer prefixes.

The square with two strip bytes, three tokens, free reset and edit and a half-bit fee per pair gives a strict reversal. At $d>k$ reset and use the pair for $45.5$ bits. At $d=k$ the same choice reaches phase five. One token is still available, yet the edit no longer works. Use two literals instead and arrive at phase six, paying **46** instead of **46.5**. At $d<k$ even this repair is too late. On the line three strip bytes and two tokens give a related resource conflict, where at $d=k$ it pays to leave the last token for a change. The square example isolates the phase effect even with a spare token.

## 7. A planar turn example, from a triangle to a nonvanishing limit

[Walks, ray counts and repeated tests](../artifacts/campaign58/previewturn.json) · [Construction](fiftyeight/previewturn.py) · [Earlier interaction law](campaign57_turngirth.md)

The earlier ring example uses distinguishable parallel arrivals. Can **actual spatial directed counts**, with no added occurrence names in the measurements, enforce the same parity? Yes. Take the triangle with route END through $(0,0),(1,0),(1,1)$. For each of its three edges also install the following directed detour.

| Edge | Detour |
|---|---|
| E | DEEN |
| N | ENND |
| D | NDDE |

The nine internal vertices are distinct, each with a forced continuation. Require every directed edge exactly $m$ times. For $m=1$ the direct and detour lanes are matched at each corner either in place or by swapping. Independent local pairing permits all eight choices. A **single complete tour** requires an odd number of swaps. This gives four cyclic choices and eight based paths starting at the origin.

The full repeated family has an exact price in ambiguity. Every based tour makes $2m$ rounds. On each side independently select the $m$ rounds using its direct edge. Thus there are $\binom{2m}{m}^3$ based walks. The counts also follow by last exits. With distinguishable occurrences an arborescence to the origin takes one of $2m$ exits at each other corner and one of $m$ at each internal vertex. Every such selection flows to the root. In the Euler count with fixed first occurrence, multiply this tree factor by the factorials of degree minus one. Free the first occurrence of the chosen directed edge and divide by $(m!)^{15}$. This gives $\binom{2m}{m}^3/2$, exactly the fixed-lane count. The support has bottlenecks of bounded size. Its entropy per departure tends to $2\log 2/5$, strictly below $\log3$. It supplies a thin-support control for the [ellipse study](campaign57_profilegain.md).

Let $X_i$ count direct arrivals that switch to a detour at the corner $i$. These are three rectangular turn readings. Each pair is independent, yet on uniformly chosen based walks
\[
  \operatorname{cum}(X_0,X_1,X_2)
       =\frac{m^3}{8(2m-1)^3}\ \longrightarrow\ \frac{1}{64}.
\]
To see this, write $a,b,c$ for the three independent balanced sign columns, direct positive, $N=2m$, and let $P$ shift by one round. The deviations of the three turn readings from $m/2$ are
$-a^\top b/4,-b^\top c/4,-c^\top Pa/4$.
Condition on the shared column for any pair. The two other columns are independent, and permutation symmetry makes both conditional marginals constant. The matrix of second moments of a balanced column is $M=N(I-\mathbf1\mathbf1^\top/N)/(N-1)$. Therefore the expectation of the product of the three dot products is
$\operatorname{tr}(M^3P)=-(N/(N-1))^3$, since the shift has no fixed points. This proves the formula. Fixing the first lane changes none of these joint statistics by simultaneous negation of the three columns. Fixing $a,c$ instead gives conditional covariance $N a^\top c/(16(N-1))$ between the first two displayed turns. By contrast independent vertex pairings give zero third cumulant. The archive checks the repeated law directly through $m=3$.

At one copy measure the ordinary [signed ray words](liv_pilot/punctures.py) at subsets of the four bounded faces. The centroids multiplied by three are $(2,1)$ for the central triangle, then $(1,-1),(4,2),(1,2)$ for the three other faces. Every individual winding agrees. The maximum numbers of distinct observations among choices of the indicated size are as follows.

| Number of sites | Based, first lane given | Based, first lane unknown | Free, four necklaces |
|---:|---:|---:|---:|
| 1 | 1 | 1 | 1 |
| 2 | 2 | 2 | 1 |
| 3 | 4 | 5 | 2 |
| 4 | 4 | 8 | 4 |

In the first column fix the first lane to direct E. All four bounded faces are necessary for the other two tasks. Under this fixed placement the ordered second coefficients already give the same numbers as the based words, and the conjugation-invariant third reading gives the same numbers as the free words. Passing to the free task can therefore **increase** the number of required marks even while reducing the number of answers.

## 8. Directory persistence and the first intervention

[All requests, controls and minimizing menus](../artifacts/campaign58/previewmarker.json) · [Verifier](fiftyeight/previewmarker.py)

### Sharp minimal conflicts on the disjoint columns

Use the [123 historical pairs of disjoint short columns](campaign56_turnbooks.md#one-choice-for-two-records), allowing neutral word 0. For one sender a request consists of two consecutive words. For $s\ge2$ independent senders it consists of one word per sender. In either case disclose the entire request, then charge a single binary marker for a common mode across the request. The two modes may have different old optimal directories on every sender. Require the exact bit price at every prefix with the same marker rule for the challenger. Each active word must attain its fourteen-bit short price at its own step. In particular a request on one sender uses at most one of the two opposite columns in each group. This restriction isolates the retained-marker conflict.

**Within this alphabet**, the maximum size of a minimal obstruction is $246s-1$. This gives **245, 491, 737** for one, two, three senders. It improves both earlier lower witnesses and supplies a sharp ceiling under the column restriction. The unrestricted problem includes more than these pair conflicts.

Indeed each group at each sender can serve either one of two mutually exclusive columns. Distinct groups can be combined in any old optimum. Each selected word costs the absolute minimum 14 body bits, and neutral word 0 always costs 17. Thus no new encoding at the second append can beat a compatible installation. Conflicts occur exactly when two requests demand opposite choices at a common group and sender. Two modes correspond to two-colouring this graph. A minimal failure is a chordless odd cycle. On a cycle of length at least five the conflicts at any one group form a complete bipartite graph covering at most two edges, since two vertices on each side would make a square and a single centre has degree at most two. Hence the length is odd and at most $2\cdot123s$.

For equality, list all group-sender addresses in group order, rotating through the senders within each group. Use one demand of type 1 at each address and between consecutive demands insert a request of type 0 on both addresses. To close the path, add a type 0 demand on the last address to the first request. For one sender the two slots suffice. For several senders no two specified demands in a request share a sender. Fill remaining positions with 0. The archive converts each request to the actual historical words and recomputes its conflicts. Removing any one request leaves an alternating path. Renewing the bit at each record instead uses two or $s$ markers and suffices on the entire alphabet, since one installed book can serve all first columns and a second all second columns.

### A second early bit, including ties

Keep the [three-credit packet component](campaign56_inside.md) with its 52 representative actions. Commit to one early packet. A sender knows the prescribed second action. In a second trial allow a third free action after disclosure. The receiver can use one of $2^b$ first actions indexed by $b$ early bits. A first action must be extendible to a full minimum. In the stronger test every optimal completion must remain possible for **some** early message, including distinct tied first actions for the same prescription. Minimize over later free actions only after requiring the exact compatibility and signed fees.

| Ordered addresses | Cases | One winner lost at 1 bit | At 2 bits | Some winner lost at 1 bit | At 2 bits |
|---|---:|---:|---:|---:|---:|
| Free, prescribed | 108 | 2 | 1 | 15 | 2 |
| Free, prescribed, free | 708 | 15 | 6 | 90 | 15 |

The two left price columns count cases with **no** early menu preserving at least one winner per prescription. The two right columns count cases failing to preserve all winners. To reproduce them take the set of minimizing first packets for each possible prescription. The first minimum is a hitting number of these sets and the second is their union size. With addresses 3,5 the row for packet 29 forces 12, packet 32 forces 14 and packet 35 forces 18. Packet 33 requires 16 or 17. Thus four names are necessary, and 12,14,16,18 suffice for at least one winner. Every winner requires six. With the third free purchase on addresses 5,2,1 the three prescriptions 7,8,11 require 30,29,33 respectively. These three names already retain all ties.

### Pages, Pascal and the polling clock

* Keep the [nine fixed pages and all 17,986 requests](campaign57_movement.md). Charge the construction again in each of two runs at positive-read surcharges 0 and 6. With a common supplemental directory the exact optimum is twice the old price at surcharge three by linearity **before minimization**. At 1,424 bits this gives 470,402 against 470,390 separately. At 1,488 it gives 469,558 against 469,338. Freezing the directory costs 12 or 220 visits respectively. If every query, including a miss, pays $\mu$ and a positive read also pays $p$, the bill is $17986\mu$ plus the old optimum at $p$. At 1,488 bits and $p=0$, the break-even miss-independent charge against 235,299 is just $448/8993$. This is a fixed-page comparison. All 1,368 page and reserve bits remain charged.
* Group the [Pascal directories](campaign56_endletters.md) by exactly the same recorded short and long lengths on different files. Six pairs of lengths recur, one on three files. At $(128,2048)$ the three files need 102 stored rank bits separately and also $\lceil\log_2\prod R_i\rceil=102$ jointly, since their admissible rank counts are 265,182,525, 15,084,504,396 and 686,353,797,976. Reading their separately placed ranks uses four aligned words. Reconstructing via the original endpoint oracle and public totals takes 43 reads with supplied masks (17 extra bits to specify them), or 44 forward and 43 backward. On four of the six recurring choices the joint rank saves exactly one bit. This comparison restricts lengths to the surviving layouts.
* With [one transient acquisition error](campaign56_repeatflag.md), require the same installed reader for the original two lexicographic orders and shuffle. Sum the actual three acquisition and comparison ledgers **before** choosing the device. A purchased repeat symbol breaks even with no latch at $6009/6920$ while a paid poll breaks even at $2003/3964$. With the lost-first-hint control these become $33/38$ and $91/180$. The four-test reader wins below the contacts. This counts explicit uses and actual checks separately. A time slot containing silence cannot silently supply an extra response symbol.

## What are the new deep connections between the recurring lines that the past campaigns revealed?

1. **A later answer need not be a coarsening of an earlier one.** The four physical turns suggested testing what happens when the same names must survive a change of receiver. The 1,437 bound survives immediate decoding but merging even a single pair of whole names at that price fails by the score inequality. Going back to the windows, remove the original obstruction itself from the obligations of the sender. Just 14 other equalities reimpose both incompatible answers. For a next test forbid those particular identifications, then require a complete physical decoder or a new weighted obstruction on every site. In reverse allow a reported split of exactly one fine history and check whether it can invalidate the no-coarsening conclusion.
2. **Paying for a common decision changes the optimization even when the feasible reports have not changed.** The first-permutation experiment predicts a difference on live directories at the same pair of fees. The exact fixed-page differences of 12 and 220 confirm the direction. Conversely a directory can separate the two prices by buying a fresh marker. Charge the marker at each input of the common-order problem, first allowing distinct orders only when the marker is present, then allowing the order to depend on just a public two-way partition of the counts. Retain the proven $457/2$ peak as a control.
3. **A turn on a real trail can carry a third-order dependence while all one- and two-centre readings agree with product sampling.** The corridor triangle takes the labelled-ring calculation to an actual count class and returns a menu problem with a strict difference between the two reading laws. Test whether a real sequence of guarded ledger operations realizes all four odd choices with the same intermediate availability and occurrence names. In the reverse direction, split a corridor by a guarded intermediate read and check the conditional covariance on each surviving class before applying the three-centre test. Neither direction presumes a shared representation of trails and ledgers.
4. **A complement law can eliminate a degree that is permitted at every separate site.** Apply the cumulative complement condition at the first open raw lengths 19 and 20, with and without allowing a change of one physical sign at the end. Conversely look for a common complemented decision tree in the moving-origin problem, where actual later addresses rather than a simultaneous linear change of coordinates determine which symmetry survives.
5. **The dates of already known symbols can carry the full adversarial price.** An extra observation at byte two leaves the same $18/5$ even though it discloses the gap before the third zero is consumed. Moving it to byte one saves $14/65$ on the square orbit. The predicted line orbit with the same optional follower misses this price even without notice. Next grant the line adversary a departure from its predicted label at a paid density and try to recover the unrestricted bound. In reverse charge a directory marker when it first becomes available and compare a fee at the first request with one at the first conflicting request. Use the fixed gap and renewed-marker controls separately.

## Reproduction

Use `python -B -m composition.campaign58 PANEL` and `python -B -m unittest test_composition58_preview` from the repository root. Each linked JSON file uses its stem as the panel name. The two native recurrences use a C++20 compiler. The optional `PREVIEW_COMPILER_DIR` points to a private compiler directory used only by `previewprice`. The two line traversals used a common executable built from the unchanged prior sources and generated their complete ledgers independently. No panel reads a new LVIII outcome to generate a different one.

## Research omissions and constraints

### Policy restrictions

None affected the questions reported here. The work concerns mathematical reconstruction, path measurements and explicit installation or encoding contracts.

### Interrupted investigations

The broad four-release colouring search was stopped during thermal pacing. Four candidate lists reached a conflict-limited search (25,000 conflicts per list) without a certificate in either direction. A preliminary local search script misread a restart line, then was repaired and rerun. The resulting heuristic attempts, including the 288-site unconstrained test, retained conflicts. These failures have no force as lower bounds. The independent 14-pair obstruction proves only its stated placement result. One exploratory small-size tour search ran longer than anticipated outside the pacing wrapper (about 2.6 CPU seconds). Its output was superseded by the shorter exact join test under pacing. It supplies no timing evidence. The first directory construction reserved its closing address, losing two requests per cycle. The independent length test caught this. Reusing the last address at the first request restores the claimed sharp length. The independent bit-string test initially passed an unhashable list to the cached writer. It now supplies the required tuple.

### Mathematical obstacles

* At the spiral the unrestricted four-release optimum, an improvement to the 38–42 one-step interval on the 625-site chronology, the separate [704-name increasing-path target](campaign56_stepshift.md), the whole-spiral targets and the absolute joint minimum remain open. Retain the prior partial-shell, two-write and [signed-lift tests](campaign57_signedcover.md). The present proof of no immediate coarsening concerns a common nested controller.
* At eighteen steps 74 remains a site ceiling. The loss calculation assumes the actual index must be decoded. It leaves whole-cell loss under drift unresolved. The translated hexagon threshold 5,761 remains sufficient, with the first necessary radius and the more general range problem open. Common orders were optimized at the original nine-step population. Extending to the large count classes needs additional reduction of the subsets and ray bills.
* The switch solution is sharp on one infinite progression. Other residues, the optimum of the extra-bit inverse by itself, the full installation of windings on new lengths, and the general second-frequency test remain open. Keep the 30-letter exception when attempting shorter lengths. The labelled compass and ring metric study runs separately.
* On arbitrary byte streams the other three rate limits, the unrestricted value of positive-start pairs on the line and the revision curves for the other three trials at positive density remain open. The new exact tariffs separate the positive strip, the restart flag and the final two endings by public cuts. Crossings at those cuts change the admissible parses. The high-strip example only refutes a conclusion on every individual language. Initial lower probes with extra comparison-state disclosures on runs of three or four zeros did not certify improvement. Allowing an optional following positive, then restricting even its value to a known periodic sequence, solved the square.
* The triangle is a new concrete support, with the exact tree count and a surviving turn cumulant. It does not improve the smooth ellipse expansion, furnish a new legal signed loan or replace the [historical trail comparisons](campaign57_turnarchive.md). Next compare the conditional sign under the historical exterior constraints and seek an exact guarded lift.

### Technical limitations

The thermal restriction remained active. All comparison timing on the outstanding hardware runs, including repeated selection and execution, remains deferred until the host is comparable. The receipts here test deterministic mathematical outputs only. Preliminary line allowance searches at $59/16$ and $147/40$ reached their layer caps without containment. On the predicted line orbit the layer search at $18/5$ reached 62 without a full repeat up to translation. The separate 16-piece inequality suffices for the stated strict control. On the square, deterministic changes of the first pair and bounded searches through a few zero-pair priorities did not certify a better price. A preliminary search exceeded its array size and was rerun with a larger buffer. The final square proof uses only the known orbit and all legal online decisions. Keep these searches distinct from the completed line inclusion check.

### Scope deviations

The directory ceiling is exact on the disjoint short-column alphabet. It does not bound arbitrary retained installations. The Pascal calculation used common lengths where recorded survivors coincide, leaving joint retraining over the other ranges to the next campaign. Page prices hold the actual page list fixed. Interleaved packets were tested through a third address, retaining one and all optimal starts. General multi-address thresholds, separate-price clocks, nonuniform phase drift and the larger-menu problem should continue from those controls.
