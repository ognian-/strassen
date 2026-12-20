# Campaign XXV · Common observations, decisions and signed schedules

20 December 2026 · [Assignment](campaign25_plan.md) · [Frozen choices](twentyfive/protocol_history.md) · [Previous measurements](campaign24_history.md) · [Tests](../test_composition25_history.py)

A single observation can be decisive for one output and useless for another. For every equal multiplicity, **one ordered commutator completes the same 23 scalar pair readings**, giving an exact 13-epoch schedule. On the finite list of signed bills, the full list of 24 changes still leaves 74 endpoint comparisons with disjoint optimal actions. On signed programs, the timing of the same operations moves both 24-slot controls from failure to success.

The eight panels below keep the previous data and operation alphabets as controls. All slot, probe and cover prices are for the rules stated at each experiment. Arithmetic is exact. EML denotes symbolic lowering. Reported gate counts omit the cost of discovering a schedule. The [JSON archive](../artifacts/campaign25/) separates elapsed time from deterministic evidence.

## Jets and the first incompatible degree

[Driver](twentyfive/jets.py) · [Complete table](../artifacts/campaign25/jets.json) · [XXIV exponent proof](campaign24_history.md)

Take $j=3^s$, $s\ge1$, and $g=(6-aX)^j(6-bX)^j$ through degree $j$. Write $c_h=\binom{j+h-1}h$ and
\[
 S_i=\sum_{h=0}^i c_h c_{i-h}a^h b^{i-h},\qquad
 [X^i]g^{-1}=S_i/6^{2j+i},\qquad
 E_p=\max_{i\le j}(2j+i-v_p(S_i)).
\]
For an arbitrary integer edit $(a,b)\mapsto(a+p^ku,b+p^kv)$ with $k\ge1$, compare the two series $p^{E_p}/g$ modulo $p^k$. XXIV's exponent laws keep $E_p$ fixed. The jump of the maximum at the last coefficient is $s+1$ at three exactly if $3\nmid a+b$, and one at two exactly if $a+b$ is odd. All other jumps are zero.

**First failure rule.** All lower $k-1$ digits agree. The following list is exhaustive. Outside it the entire jet agrees modulo $p^k$. In particular the truth value and first failed degree are constant from $k=2$ on, for fixed $a,b,u,v$.

* At three, failure occurs at degree $j$ exactly when $3\mid a+b$, $3\nmid u+v$, and either $k=1$ or $3\nmid a$.
* At two with both endpoints even, put $A=a/2,B=b/2$. Odd $u+v$ fails at degree one. For odd $u,v$ the first failure is at degree two precisely when $A,B$ have the same parity at $k=1$, or different parity at $k\ge2$.
* At two with both endpoints odd, put $d=(j-1)/2$. Failure occurs at degree $j$ exactly when $u+v$ is odd, $d$ is even, and $E_2=3j-1-v_2(c_d)$.

The rule at two holds for every odd $j\ge3$. The high-digit tests include negative shifts as well as shifts larger than one digit.

**Proof at three.** For $1\le h\le j$, $v_3(hc_h)=s$. This follows by removing the factor $j$ and comparing $v_3(j+r)=v_3(r)$ for $0<r<h$. An order-$\ell$ change in a single power multiplied by $c_h$ has valuation at least
\[
 k\ell+s-v_3(\ell)
\]
by $\binom h\ell=(h/\ell)\binom{h-1}{\ell-1}$. This exceeds $k+s$ for $\ell\ge2$. Change the two arguments successively. When $3\nmid a+b$, $E_3=3j$ makes integrality immediate. For opposite units $E_3=3j-s-1$, so only the degree-$j$ coefficient can fail. The two derivatives of $S_j$, divided by $3^s$, reduce to $a^{j-1},b^{j-1}$ since $c_h$ vanishes modulo three for $0<h<j$ and $c_j\equiv1$. The last digit therefore changes exactly when $3\nmid u+v$. For two nonunits $E_3=2j$ and the scaled arguments are $a/3,b/3$. The valuation estimate at precision $k-1\ge1$ suffices. For $k=1$ all positive degrees below $j$ vanish and the top coefficient reduces to the sum of the scaled arguments, up to a fixed unit.

**Proof at two.** For opposite parities orient $b$ even and put $\alpha=\operatorname{popcount}(j)-1$. XXIV gives $E_2=3j-\alpha$ and $v_2(c_{j-r-h})\ge\alpha-\lfloor(r+h)/2\rfloor$. At degree $j-r$ the change in a monomial containing $b^h$ contributes another $k+\max(h-1,0)$ powers of two. After normalization the total is at least $k$ since $r+\max(h-1,0)\ge\lfloor(r+h)/2\rfloor$.

For two even arguments $E_2=2j$. Up to a fixed unit in each degree compare $(1-AX)^{-j}(1-BX)^{-j}$ with arguments edited by $2^{k-1}u,2^{k-1}v$. At $k=1$ two odd edits interchange different parities, leaving the series fixed. For equal parities they toggle both, changing degree two since $(1-X)^{-2j}\equiv(1-X^2)^{-j}$ modulo two. For $k\ge2$ divide the relative change by $2^{k-1}$ and reduce modulo two. The result is
\[
 jX\left(\frac u{1-AX}+\frac v{1-BX}\right).
\]
Its linear and quadratic coefficients give the stated rule, including complete agreement when the displayed series vanishes.

For odd arguments write $M=a+b$, $P=ab$. In $(1-MX+PX^2)^{-j}$, divide degree $2r$ by $c_r$. The terms are
\[
 \frac{(j+r)^{\overline h} r^{\underline h}}{(2h)!}
 M^{2h}(-P)^{r-h},\qquad 0\le h\le r.
\]
Here the bars indicate rising and falling products. At degree $2r+1$ divide by the same $c_r$ and multiply each term above by $M(j+r+h)/(2h+1)$. Since $M$ is even, its $\ell$th power changes by a multiple of $2^{k+\ell-1}$ for $\ell>0$. Using $v_2((2h)!)\le2h-1$ for $h>0$, all even terms are stable through $k$, and odd terms with $h>0$ through $k+1$. The odd term with $h=0$ changes by $2^k(j+r)(u+v)$ times a unit modulo $2^{k+1}$. The final normalization can lose one digit here only if the even degree is critical, $E_2=2j+2r-v_2(c_r)$, and $r$ is even. For such $r$, if the next even degree exists it raises this score by $2+v_2(r+1)-v_2(j+r)=2$. Only the last odd degree can fail.

**Measurements.** The driver computes $S_i$ independently by the differential recurrence and compares the previous convolution and jump controls on 192 endpoint pairs across three sizes. At $k=1,2,3,5,7$ the two-adic edit grid has 152 failures out of 768 per precision. At three it has 360 of 1,728 at $k=1$ and 288 thereafter. Two further signed lifts of every digit pair give the same residues. The reverse question uses unordered pairs of endpoints and compares only equal exponents with differing residue multisets. At $k=1,2,3$ there are **633 identical normalized readings among 5,100 such comparisons**. All 5,100 have coincident forward coefficients, as expected since every forward coefficient through degree $j$ contains $6^j$ and $k\le3$. Agreement of the normalized jets does not identify the edited endpoints.

## Witness menus across two primes and all prefixes

[Driver](twentyfive/witness.py) · [Menus, matchings and vertex covers](../artifacts/campaign25/witness.json)

Let $A,B$ be the two derivative columns of $6^{3j}/g$ in degrees 1 through $j$. Each prefix receives the pooled observation $Au+Bv$ modulo $p^k$ and may request selected rows of $Au$. The goal is to recover both summands on that prefix. Require one physical menu for primes 2 and 3 and all caps $k=1,2,3$. For independent digits both amplitudes vary. Repeated digits impose $u=v$. Compare raw coefficients, division by the gcd of the entire pair, and division by each prefix's own gcd.

**Two-prime certificate.** At one prefix let $m,n$ be the smallest valuations of $A,B$. With independent amplitudes there is an obstruction exactly when $m,n<k$ and the two primitive column reductions are proportional. With repeated amplitudes require $m=n<k$ and opposite reductions. Indeed, project a pooled-zero pair onto its first summand. This is injective into a cyclic group, so every nonzero ambiguity subgroup contains the same order-$p$ line. In the independent case this line is present exactly when
\[
 p^{k-1-m}A+c\,p^{k-1-n}B=0\pmod{p^k}
\]
for a unit $c$. For repeated amplitudes the same scalar must act on both, which gives the second criterion. A row detects every nonzero ambiguity exactly when it detects the line. The useful rows are precisely those attaining the minimum valuation in each column. They coincide whenever there is an obstruction. The driver checks this calculation independently by capped Smith elimination or the repeated-column valuation.

For a fixed endpoint pair and one prime, successive minimum-position sets can only grow by appending indices until a lower minimum appears. Then the new set is disjoint from all earlier ones. Scaling a prefix changes none of its minimizing positions. Delete redundant supersets, leaving disjoint families $L,R$ at two and three. Join two sets when they share an address. One address can meet at most two demands. In any cover, assign each demand to one selected address. Those with two assigned demands form a matching. Conversely pick a shared address per matched pair and one address for each unmatched demand. Thus the exact size is
\[
 |L|+|R|-\nu(L,R).
\]
Each report contains a maximum matching, a vertex cover of the same size, and an independent recursion over the original hitting clauses. The example $a=b=-2,j=3$ needs one row from $\{1,2\}$ and also row 3. This preserves the two-row obstruction at the final prefix.

**One menu across all 64 pairs at each size.** Pool the resulting clauses and solve them afresh by hitting recursion. Disjointness within a prime is only guaranteed for a fixed pair. The entries below give all prefixes followed by the last prefix alone.

| $j$ | Independent raw | Independent global gcd | Independent prefix gcd | Repeated raw | Repeated global gcd | Repeated prefix gcd |
|---|---|---|---|---|---|---|
| 3 | 3 / 3 | 3 / 3 | 3 / 3 | 2 / 2 | 2 / 2 | 2 / 2 |
| 9 | 2 / 1 | 4 / 2 | 9 / 2 | 2 / 1 | 4 / 2 | 9 / 2 |
| 27 | 0 / 0 | 4 / 3 | **27 / 3** | 0 / 0 | 3 / 2 | **20 / 2** |

The zero entries concern recovery of summands already vanishing at these small caps. They indicate no general invertibility.

**Back to actual edits.** Replace the requested summands by the nonlinear jet edits at $(a+6^ku,b+6^kv)$ for all $u,v\in\{0,\dots,5\}$, using the product of the two minimal local normalizers. Retain the globally primitive pooled derivative as the available observation. For every equal pooled prefix with unequal nonlinear readings, impose the clause of separate rows which distinguish that pair. This reduction is exact because a function of the observations exists precisely when each fibre has a single required answer. For each size and either amplitude law, 56 of 64 endpoint pairs need no additional reading and eight need one. **Degree one alone works simultaneously** across both laws, every pair, precision and prefix here. Recovering the nonlinear result can therefore require much less than separating both tangent summands.


## Packing after three losses

[Driver](twentyfive/packing.py) · [Every failed history with physical trees](../artifacts/campaign25/packing.json) · [Pair prices](../artifacts/campaign24/packing.json)

Use the previous 47 physical addresses and frozen repair rule. For either joint or projected pricing let $C_{ij}$ be the excess bill of the incumbent on losses $i,j$ against the best bill for that pair. Given losses $x,y,z$, restore one address, lose a fourth address $q$, then restore one more. If the first choice was $x$, optimal recourse costs
\[
 c_x(q)=\min(C_{yz},C_{yq},C_{zq}).
\]
Cyclic permutation gives the other choices. For each of the 44 futures keep the entire set of actions within $\epsilon$ of the least recourse price, with $\epsilon=0$ and 63. We ask either for one admissible action or for the whole admissible set. All 16,215 initial triples are checked at both budgets. Physical question trees are solved on all 261 joint and 224 projected zero-budget failures. At 63 the remaining failures on these menus number **255 joint and 22 projected**.

**Arbitrary subsets.** Let $H$ be the minimum number of first actions hitting every admissible set. If all ties must be reported, replace $H$ by the number of distinct admissible sets. These are exact leaf demands. A leaf must supply a common answer. Conversely assign each future to one of the selected answers and classify these blocks. Asking a subset count on one hidden address is a yes/no question. Trim the question to the remaining candidates. Every internal yes child needs a reset before another informative question. Every no child can continue within the epoch. With depth $d$ and $r$ resets, the exact capacity is
\[
 C(d,r)=\sum_{j=0}^{r+1}\binom dj.
\]
At zero resets each yes response must end in a leaf, giving $d+1$. The first question otherwise combines a yes subtree with $r-1$ resets and a no subtree with $r$. This proves both the upper bound and attainment by induction. All 485 zero-regret failures are resolved by **one** unrestricted question if any optimal first action is accepted. With all ties and fresh probes 168 joint and 113 projected failures need two questions, the others three.

For ordered threshold questions count the fewest compatible contiguous segments instead. Always taking the longest legal prefix works, since shortening the start of a later segment preserves compatibility. The same capacity proof applies to ordered blocks. For singleton questions one may accept the largest compatible residual group and ask about each outsider, attaining $44$ minus the maximum group size. The all-no branch proves the lower bound. On joint zero-regret failures the worst costs for one action are ten singleton questions or 11, 5 and 4 ordered questions at zero, one and unrestricted resets.

**Physical questions.** Use equality to one chart base or a binary digit of the row index, allowing complements. A physical mask may be restricted to currently possible addresses. For active set $S$, test $A=S\cap M$ in either orientation. At fixed depth a split costs $|A|$ plus the larger child price. Deduct one reset on the yes branch whenever that branch needs a further question. A zero-cost leaf must satisfy the full intersection test. The recursion tries all useful splits in increasing depth, then minimizes worst tested addresses. A path can use a physical predicate at most once informatively. The fixed fresh control enumerates all subsets of the original predicates and checks every resulting fibre.

| Requirement at zero regret | No reset impossible | One reset impossible | Worst fresh adaptive depth | Worst fixed fresh depth |
|---|---:|---:|---:|---:|
| Joint, one choice | 11 | 0 | 5 | 7 |
| Projected, one choice | 0 | 0 | 2 | 2 |
| Joint, all ties | 236 | 2 | 6 | 8 |
| Projected, all ties | 224 | 33 | 5 | 8 |

At zero regret the projected 224 split into 165 single-probe and 59 two-probe decisions even without resets. With fresh probes the joint one-choice depths 1 through 5 have counts 208, 18, 18, 11 and 6. The maximum tested address counts at their minimum depths are 32 joint and 20 projected. These prices concern one hidden loss. In the corresponding retention question the allowable chart itself can also change.

## Marks, depth and optimality

[Python certificates](twentyfive/marks.py) · [Exact count search](twentyfive/marks.cpp) · [Decisions and controls](../artifacts/campaign25/marks.json)

Use every previous panel, including all fixed outside-label assignments. Each family has at most ten query labels and at most 81 possible recipes. Toggle a protected label and then another, permitting immediate undo. A probe counts present labels in any subset of the query window. Until a reset, each label may be probed once. At the common deadline we require a feasible signed replacement and the correct minimum price after **each** toggle, including a failure answer if appropriate. In the early case both toggle indices are disclosed before asking. In the late case the same observations must suffice for every pair of toggles, with the indices revealed before returning the answers. Each report gives the worst early depth over its histories. Every proposed signed recipe was rechecked with the original signs and the 24 failed supports with matched separate ranks remain infeasible.

For one task, group states by price and within each price retain all inclusion-maximal sets sharing a feasible signed replacement. This is computed by refining the possible replacement bitset by each state's availability. Combine tasks by intersecting the resulting state sets in every way and deleting redundant subsets. A leaf is legal exactly when the whole remaining state set fits into one such block. Three pairwise compatible sets of replies can have empty total intersection, so pairwise comparisons alone are insufficient.

The depth decision uses the remaining hidden states, touched labels, remaining resets and depth. Remove constant bits from a question and try each informative count partition. A reset on a disjoint question can wait until the first overlap. This never introduces a conflict and leaves at least as many future labels available. With no remaining reset, states agreeing on all unused bits must have a common answer. The independent Python replay verifies every chosen tree including leaves, reset counts and displayed label totals. The optimized quantity is depth. The label totals are bills for particular attaining trees.

| Question rule | Families with a late-disclosure penalty out of 1,384 |
|---|---:|
| Previous single-bit questions | 393 |
| Counts with no reset | 388 |
| Counts with one reset | 266 |
| Fresh counts | 260 |

The 515,903 early histories include the 68-recipe family of 1,118,792 with late depths $8,5,4$ and early depths $6,4,4$. For 1,196,568 the second menu at outside assignment 1 has 24 recipes, with $6,4,4$ late versus $3,3,3$ early. The full previous family and controls remain fixed.


**When the price must be attained.** As a stronger second pass require the same returned signed replacement to attain the quoted price in every state. Use all minimum-price ties. This increases late depth on 45, 16 and 12 families in the three reset regimes, and early depth on 23, 26 and 26. The new late-versus-early penalties are 391, 259 and 249. A stronger success criterion can narrow this gap because early decisions also get harder.

**Digit transfer.** The previous 48 failed tangent-to-jet controls extend to 720 instances of 63 distinct base-six digit pairs. Interpret the two digits as toggle indices among the first six window positions. For each indistinguishable pair check the same hidden recipe at each of the two deadlines, on every eligible window. The denominator is 12,844 recipe/deadline cases per distinct digit pair, without reweighting by the number of times a pair arose. There are 138,852 price conflicts, all with a common feasible answer. Requiring attainment reveals **2,201 further equal-price failures**. At 1,196,568, menu 2, outside assignment 8,192, recipe index 31, the histories $(0,0)$ and $(3,1)$ at their first edits each cost eight. A feasible replacement is shared but their cheapest sets are disjoint. The link uses the digits to select actual histories. It makes no identification between the underlying derivative and sign spaces.

## Pascal scalar probes

[Driver](twentyfive/pascal.py) · [Bases, prices and optimizer examples](../artifacts/campaign25/pascal.json) · [Old four-letter order thresholds](campaign24_history.md)

Order the four letters by first appearance. A scalar cell fixes the letters at specified slots and sums the bill over all matching words. Its 24 integer entries count matching words in each first-appearance order. The driver propagates prefix counts and counts of legal completions. A new letter can be introduced only when next in the order. The resulting matrices agree with direct word enumeration on the small controls. All full-rank recoveries are over the rationals. A successful elimination modulo 10,007 supplies a nonzero integer minor. The selected bases also undergo exact recovery on all 38 previous signed bills.

**Homogeneous cost.** With unequal counts the previous theorem gives order two. On the 12 unequal sorted positive contents through three plus $(1,2,3,4)$ the full-rank schedule achieves **24 cells in 12 epochs**. Pair probes use positions among the first four, with no position reused inside one epoch. We augment a set of independent rows under quotas of four per slot pair. A dependent candidate can exchange with any row of nonzero coefficient in its basis expansion. A full quota needs an exchange within that pair group. An alternating path can extend the selection by one. The final witnesses can be checked directly, independently of the search. Group complementary slot pairs into epochs. Rank 24 requires 24 readings and at most two pairs fit per epoch, proving optimality on the selected contents.

Equal contents annihilate the alternating sign on every two-slot cell by swapping two letters absent from the prescription. For triple probes limited to the first four positions the first three distinct letters isolate an order. Twenty-four such cells cost 24 epochs. This is the homogeneous triple rule. A mixed schedule can do better.

**Touch and revisit prices.** Permit one-position cells on all $N$ slots, pairs among the first four or between the first and a later slot, and triples at the first three. If all single-position readings have rank $r$, any full basis costs at least $48-r$ touches. Equal multiplicity requires at least one triple, adding one. Charging one further unit per repeated position adds at least the number of touches minus $N$. The selected 24 cells attain both bounds simultaneously by spanning the full single-position space and touching all positions. Costs before revisit charges range from 30 at $(1,2,3,4)$ to 39 on each equal content. At equal multiplicities one, two and three the additional charges are 35, 31 and 27. This price counts individual revisits. Epoch prices instead charge for clearing a whole set of previously touched positions.

**Finite decision control.** The previous 38 signed bills have 29 distinct change vectors. At both $(1,1,1,2)$ and $(2,2,2,2)$ one observation, letter 1 at slot 0 with zero-based addresses, determines the whole change vector among these 29 and hence its entire minimizing set. The worst signed answer widths are 27 and 32 bits. A constant observation fails. This is exact classification on the given list. Two originally different endpoint bills can yield identical changes. Among the ten zero changes, compare all 45 pairs at each of two endpoints. The original optimizer sets are disjoint in 74 comparisons and unequal but overlapping in four. For example, steps 8 and 11 at endpoint 0 require order 13 versus orders 16 or 17. Even full changes cannot recover the original optimizer. The driver recomputes the original rays including their eight interpolation defects.

## A current for every equal content

[Driver](twentyfive/chiral.py) · [Scans, integer certificate and signed currents](../artifacts/campaign25/chiral.json)

**Universal pair basis.** For every integer $m\ge1$ the same 23 scalar pair cells among the first four positions have rational rank 23 at content $(m,m,m,m)$. The one-dimensional kernel is alternating sign. The certificate uses the addresses in `bridge[0].cells`, ordered first by the six lexicographic slot pairs, then by cell $4u+v$. Their quotas are $(4,4,4,4,4,3)$, so complementary pairs fit in twelve epochs.

To certify the unbounded parameter, divide each row by the number of words in one order class and multiply by $(4m)^{\underline4}/m^2$. A first-four prefix with $h$ distinct letters and multiplicities $n_i$ contributes
\[
 \frac{24}{(4-h)!}\,\frac{\prod_i m^{\underline {n_i}}}{m^2}
\]
when its introduced letters form the corresponding prefix of the prescribed order. Indeed the unconstrained probability of that prefix is the product of falling factorials divided by $(4m)^{\underline4}$. The unseen labels then have equiprobable orders. Conditioning on the full first-appearance order multiplies by 24. Every selected pair prescribes two different letters, so the resulting entries are polynomials of degree at most two. Delete the final column. The $23\times23$ determinant $F(m)$ has degree at most 46. Exact fraction-free elimination at $1,\dots,47$ and forward differences give
\[
 F(m)=\sum_{k=0}^{46} \Delta^k F(1)\binom{m-1}{k}.
\]
The archived `newton` sequence has **45 positive entries followed by two zeros**. The first is $55572324035428505185378394701824$. This proves positivity on every positive integer. No extrapolation assumption enters. The driver also compares the polynomial construction with direct prefix counts for $m$ through five.

An equivalent factored certificate exposes the exceptional primes. Put $Q(t)=42+180t+284t^2+217t^3+83t^4+13t^5$. Then
\[
 F(m)=2^{68}3^{23}m^{21}(3m-1)(2m-1)^4(4m-3)^{12}(2m-3)Q(m-2).
\]
The tests compare this expression with the Newton form at all 47 interpolation points, proving equality by the degree bound. At one both $2m-3$ and $Q(m-2)$ equal $-1$. At integers $m\ge2$ all factors are positive. This describes the chosen normalized cofactor. Assessing the entire physical row lattice at a prime still requires the row scaling and the other minors.

**A single extra matrix.** Put $J=\operatorname{diag}(1,1,0)$, $L=E_{22}$, $R=E_{22}+E_{12}$ and take
\[
 D=-E_{11}+E_{23},\qquad U=J+D.
\]
Use the four letters $(J,L,R,U)$ in this order. Start with the one fixed marker $D$ and apply the letters of a word by successive right brackets $V\mapsto[V,A]$. Sum the $(1,3)$ entry over all words in each first-appearance class. The difference of the sums for even and odd orders equals
\[
 \boxed{\quad (-1)^{m+1}\frac{(3m-2)!}{m!\,(m-1)!^2(2m-1)}\quad}.
\]
Thus one actual ordered current supplies the missing scalar at **every** equal multiplicity over the rationals.

The determinant of the physical 24 readings follows immediately. In lexicographic order the final permutation is even. The vector of signed maximal minors of the 23 pair rows therefore equals their last cofactor times the alternating signs. Append the marked row and expand along it. With $C_m=(4m)!/(24(m!)^4)$ words per order, the determinant is the boxed gap times $F(m)\bigl(C_m m^2/(4m)^{\underline 4}\bigr)^{23}$. The tests verify this against direct elimination of the physical matrix through multiplicity three.

**Proof.** After the first letter the matrix is strictly upper triangular. Write $(x,y,z)$ for its entries at $(1,2),(2,3),(1,3)$. The first bracket always has $y=-1$. It has $x=-1$ when the letter is $R$ and $x=0$ otherwise. Subsequent right brackets give

| Next letter | New $x$ | New $y$ | New $z$ |
|---|---:|---:|---:|
| $J$ | 0 | $-y$ | $-z$ |
| $L$ | $x$ | $-y$ | 0 |
| $R$ | $x$ | $-y$ | $-y$ |
| $U$ | $x$ | $-y$ | $x$ |

The final letter other than $J$ overwrites $z$. If it is $L$, the contribution is zero. If it is $R$, exchange $L,U$ throughout the word. The result has opposite first-appearance sign and identical final value, so these cancel. The sole surviving words begin with $R$, have $U$ as their last non-$J$ letter, and put all $m$ copies of $J$ after it, since an earlier $J$ would kill $x$. Each contributes $(-1)^{m+1}$. Between the first $R$ and the final $U$ the multiplicities of $L,R,U$ are $m,m-1,m-1$. The order $R,L,U,J$ is even and $R,U,L,J$ is odd. The difference of their relative frequencies is $m/(2m-1)-(m-1)/(2m-1)$. Counting the middle words proves the formula. The first signed differences are $1,-4,42,-600,10010,-183456$. A dynamic sum over letter counts with first-appearance signs checks through eight, and literal word enumeration checks through three with exact reconstruction of every signed bill.

**Cost and limits.** In a menu consisting of pairs and one dedicated current reading, each current occupies its own epoch. The exact schedule uses 23 pair probes plus the one current, giving **24 readings in 13 epochs**. The lower bound is rank 24, at most two pairs per epoch and a mandatory independent reading outside the pair subspace. Replacing the current with one triple prescribing three distinct initial letters also completes the same basis when that reading is allowed in a dedicated epoch. This counts readings. Evaluating a current over a long word entails $4m$ bracket operations after loading the initial matrix. The construction is a finite-dimensional commutator experiment. It does not construct a chiral algebra or identify a unique extension of the earlier representation.

**Search and negative controls.** Merely inserting a fixed marker while keeping the two equal letters leaves their transposition symmetry intact. At $m=1$ the unmarked alternating sum of left combs always vanishes by Jacobi on the first three letters. At dimension two $J$ becomes the identity, so every word in this alphabet vanishes under the bracket. In dimension three a one-entry $D$ inside a diagonal block leaves $J$ central. An off-block entry gives a square-zero off-block space preserved by the block-diagonal matrices. The repeated $J$ term cancels, and inserting that off-block $D$ twice kills the bracket. This proves minimal support two for the marked $m=1$ construction with this alphabet. Enumerating all signed one-entry and two-entry matrices and all marker positions gives 156 hits out of 720 two-entry marked tests at $m=1$ and 388 of 1,296 at $m=2$. At $m=2$ even the unmarked two-entry variant has 40 hits among 144 tests.

The positive-sign control $D_+=E_{11}+E_{23}$, used at both sites as before, yields marked even and odd totals $(7,8)$, $(898,920)$ and $(142154,142756)$ for the first three multiplicities. Its unmarked totals are $(0,0)$, $(-6,6)$ and $(-78,78)$. These also demonstrate a local limitation. At $m=2$ the pair family has rank 23 modulo 11. The unmarked row completes it while the marked one annihilates the alternating vector. At $m=3$ modulo 13 the roles reverse. At smaller primes many pair rows themselves lose rank. The archive tests the whole matrix with both rows individually and together.

## Pricing the held history bit

Use the previous eight-label ordered-current task with two omissions among six interior labels. For a hidden two-set $S$ and touched set $T$ in the current epoch, the cumulative scalar $V_h$ at $h=|S\cap T|$ takes values $(8352,5568,3712)$. The driver reruns all seven- and eight-label controls, including fixed and adaptive schedules, mixed costs and literal signed evaluations. With one reset the previous eight-label minimum at depth four was six attachments adaptively and eight with a fixed word.

Now take one extra independent bit $e$ and hold the positive-sign marked reading $7+e$ above. At one chosen probe per path pay one extra attachment and report the single integer $V_h+\alpha(7+e)$ instead of $V_h$. No second scalar is disclosed at that step. This explicitly defined joint measurement is a sum of the two computed readings. The three nonunit amplitudes are the pairwise differences of the original response levels. Use counts on disjoint masks until a reset. A standalone marker can use the empty mask. Minimize depth, then the worst number of attached labels including the marker. In the table each entry gives depth and attachments.

| Reset cap | Adaptive, all four amplitudes | Fixed $\alpha=1$ | Fixed 1,856 | Fixed 2,784 | Fixed 4,640 |
|---|---|---|---|---|---|
| 0 | 5 / 6 | 5 / 6 | 5 / 6 | 5 / 6 | 5 / 6 |
| 1 | 4 / 7 | 4 / 9 | **5 / 6** | **5 / 6** | 4 / 9 |
| 2 or more | 4 / 7 | 4 / 8 | 4 / 8 | **4 / 10** | 4 / 8 |

Fixing $e$ recovers a valid policy for the old problem after subtracting known offsets. Every successful policy must use the marker to distinguish the two values at a given $S$. This proves the adaptive lower bounds. The adaptive search stores all remaining $(S,e)$ possibilities, the touched set, remaining depth and resets, and the availability of the marker. Its witnesses meet these bounds. Literal replay also checks that the same response history always receives the same next action.

For fixed schedules, enumerate every partition of probe positions into epochs. Each of six labels has at most one attachment per epoch. Equal attachment columns leave two two-sets indistinguishable, so enumerate six distinct columns up to relabelling. The two-column sums must all differ even with the bit fixed. A candidate marker position is illegal precisely when two signatures agree everywhere else and differ there by $\alpha$ in absolute value. Test every marker placement. This proves the fixed depth-four exclusions and the minimum attachment costs at depth four. At depth five the no-reset witness spends six. At least five interior labels must be touched to leave at most one zero column, and the marker adds the sixth. The extra probe at adjacent-level aliasing can therefore reduce attachment charges under the depth-first objective.


## Stock and one signed merge

[Driver](twentyfive/stock.py) · [Literal bridge nodes and origin logs](../artifacts/campaign25/stock.json) · [Previous split bounds](campaign24_history.md)

Retain trial `dc56932e`, the 25 initial terms, 17 available sources, the exact selector and the protected and sealed ownership checks. Rebuilding the 37,030 original services gives 35,623 eligible services. Of 634,481,253 unordered pairs, 426,846 meet the relaxed R2 condition, none covers a minimal literal deficit, and monotone availability stays at 25. The split-only controls reproduce 31 without the fixed inverse services and 33 with both required. The added operation reverses a signed single-factor split of two available surplus terms. Their common factors must agree after legitimate sign movements. The changing factor sum must be another signed singleton or signed pair on nine coordinates. The full integer tensor identity, dictionary columns, resource use and designated output are checked separately.

**An execution at 32 with both services.** Write $Y=$ `c056b44e`, $Q=$ `df69b5f6`, $P=$ `274745f3` and $Z=$ `476dcea0`, where $Z$ is R2. The fixed services realize $P\leftrightarrow Y+Q$. The first seven ordinary split nodes in `solutions.no_repeat` give the following prefix. Each name abbreviates the literal signed term digest in the archive.

| Node | Consumed | Produced | Live |
|---|---|---|---:|
| 0 | `e734ab0f` | `d36327d3`, `292a14fc` | 26 |
| 1 | `292a14fc` | `89a97371`, `506bafc8` | 27 |
| 2 | `506bafc8` | `dc2cedf5`, `372a237a` | 28 |
| 3 | `dc2cedf5` | $Z$, `94ab2f8f` | 29 |
| 4 | `89a97371` | `de5bde7e`, `3fff7716` | 30 |
| 5 | `de5bde7e` | $Y$, `1b0018c1` | 31 |
| 6 | `1b0018c1` | $Q$, `32e2ea52` | 32 |
| 7, fixed reverse | $Y,Q$ | $P$ | 31 |
| 8, fixed forward | $P$ | $Y,Q$ | 32 |
| 9, signed merge | $Q$, `32e2ea52` | `1b0018c1` | 31 |
| 10, designated | $Y$ | `4bf9aba0`, `d6029da8` | 32 |

The merge keeps $(e_2+e_5)\otimes(e_1-e_6)$ fixed. Its final factor is
\[
 (e_3-e_6)+(e_7-e_3)=e_7-e_6.
\]
Algebraically this reverses split 6. The $Q$ from node 6 was spent by node 7. The actual merged occurrences are output 1 of node 8 and output 1 of node 6, with zero-based slots. Every prefix passes the live, unique-column and ownership checks. The archived operations also pass hydration and the original selector. The added relations have no inherited catalogue resource IDs.

**What was exhausted.** The previous distance recurrence separates three signed axes after fixing the orientation of each leaf and the axis of each fork. At a fork minimize the two child scores over the legal splits, then take the shortest path to that split. Enumerate all attaining choices, all shortest interposed paths, all orientations, every singled-out leaf at the upper fork and all allowed roots. Use the displayed depth-first traversal convention, reverse then forward, a terminal surplus merge and the designated operation. There are 28 seven-split $Y,Z,P$ paths and 188 $Y,Z,Q$ paths. None of the former and 144 of the latter pass the prefix tests. Of 104 possible signed joins, 24 fail designated ownership. All 80 successes use the returned $Q$. Of these, 48 algebraically reverse one ordinary split and the other 32 have an earlier ordinary split equal to the forward formula. In the latter cases the service resource itself is still used just once. The search found no witness avoiding both forms of algebraic repetition in this family. For the two representative words the archive checks all 24 permutations of the final four actions using both prefix simulation and the cumulative consumption bounds.

**Lower bound for a surplus-only output.** Suppose the merged output serves no later operation and is not the final R2 witness. At peak 31, net size would allow at most six ordinary splits, since the two fixed services have net zero size and the merge offsets the designated step. Deleting the merge from the ancestry of required occurrences leaves the XXIV ordinary split bounds. Each of $P,Y,Q,Z$ requires four steps individually. The minimum joint costs for $P,Z$ and $Y,Q$ are six and five. The single-source bounds for $Y,Z,P$ are $8,7,8$ according to the singled-out leaf, and $8,7,7$ for $Y,Z,Q$. Different sources require at least eight. With the designated relation last, the required $Z$ has only ordinary ancestors. The earliest service costs at least four ordinary splits, and reaching $Z$ from either service requires at least three more. Taking the reverse first therefore requires the ordinary leaves $Y,Q,Z$. Taking forward first already requires $P,Z$ and one additional ordinary $Y$ because the other two operations each need $Y$. Either order needs at least seven. This proves sharpness at 32 when the merge returns only surplus and the designated operation runs last. The proof makes no lower-bound claim for a merge used to produce an intermediate required factor, for different catalogue operations, or for arbitrary changes of the designated service.

## EML, signed seed lifetimes and edited state

[Driver](twentyfive/eml.py) · [Seed ownership, block schedules and gates](../artifacts/campaign25/eml.json) · [Original controls](../artifacts/campaign24/eml.json)

Count one live slot per numeric register, constant and retained ownership label. At an arithmetic step the result is allocated while the last-use operands still exist. Replay the active register set at every gate and charge the independent label intervals inclusively. Both source and lowered graphs use their construction order. Compute signed source outputs on exact rationals. The lowered graph is charged structurally, without approximate evaluation of its exponentials. A label occupies one slot irrespective of its encoding length. This is a storage model, with the original signed seed lists retained for audit.

**Signed planes.** The two controls have $b=(4,3),(-2,-3)$ and common left factor $(2,3)$. Reconstruct the two original right factors by summing their distinct signed binary planes and powers. Each raw seed carries its map index, two exponents and both signed factors. Rebuild all 36 or 20 raw terms and the six canonical merged terms in each case. Each merged contribution retains the indices of every contributing raw seed. The archive also prices the weaker convention of replacing all those labels by a single aggregate label.

A label arrives either before the program or at the first arithmetic demand for its term, including shared subexpressions. It remains through that term's last direct output accumulation. For a lowered source operation charge its implementing subgraph after removing the operand subgraphs. Compare building all contributions first with inserting each into the output sums as it becomes available. The lowered peaks in the table include every seed occurrence.

| Program | $(4,3)$ batch / stream | $(-2,-3)$ batch / stream |
|---|---:|---:|
| Original two maps | 26 / 26 | 26 / 26 |
| All planes | 68 / 67 | 52 / 51 |
| All planes, immediate accumulation | 59 / 59 | 46 / 45 |
| Six merged terms | 58 / 58 | 44 / 44 |
| Six merged terms, immediate accumulation | 57 / 57 | 40 / 40 |

The two numeric-only maps previously fit exactly at 24. A constructive repair works with both signed labels resident throughout. Evaluate both inner products before applying either outer vector. This gives source and lowered peaks **9 and 20** at the original 12 and 564 gates. Sum those inner products to $v$ first and share $v+v$ between outputs $2v,3v$. The peaks become **8 and 20**, with **9 and 326 gates**. A finite follow-up tries map order, constant side, common denominator, binary addition chains for integer factors, shared outer multiplication and deferred common scaling. All 48 parameter choices per instance are recorded, including equivalent choices. The smallest measured lowered peak is 17 at 627 and 564 lowered gates respectively. These are constructive schedules, with no global architecture lower bound implied.

**Walsh patches.** Retain 16 old inputs and 16 old outputs. For each changed address, load the replacement value and one signed ownership descriptor together. Keep the descriptor from arrival through the last output update using its difference. Keep the new numeric value to the next state. The old value can expire after the difference. All 16 signed additions or subtractions per address are verified from the actual column. A restart discards the old outputs and their edit state and uses the previous blocked direct menu on the new 16 inputs. The patch ownership convention applies only to incremental replacements. Full-run numeric input costs and patch descriptor loads remain separate.

Test every cyclic start at each width 1 through 16 and the four additional sorted wraparound histories of the actual stream. A block of consecutive incoming edits arrives at the first demand of its first member, with the first block resident at launch. Singleton arrivals give the same peaks as waiting until the very first demand. For each phase, partition the singleton occupancy curve into intervals beginning at successive demands. In the interval for edit $i$ inside a block ending just before $b$, preloading contributes exactly $2(b-i-1)$ extra slots. At launch charge the entire first block. The archive checks every block on all 260 histories. A block of length $k$ has peak **$33+2k$ at source and $36+2k$ after lowering**. Taking the maximum over blocks gives the price of a partition. Dynamic programming over possible next cuts minimizes the number of arrivals at each shared cap. The driver also replays each winning policy by a separate inclusive-interval sweep.

At width eight there are 128 contiguous partitions for each start. The combined peaks 38, 40, 42, 44, 46, 48, 50 and 52 occur respectively 1, 33, 47, 27, 12, 5, 2 and 1 times at every start. The numeric-only stream had peaks 34 and 37. The signed stream needs 35 and 38. At cap 43 the earliest minimum-block schedule cuts after edits 2, 5 and 8, giving peaks 39 and 42.

| Shared cap and policy | Fresh steps including initialization | Patch arrivals | Patch labels | Source gates | Lowered gates |
|---|---:|---:|---:|---:|---:|
| 37, numeric-only stream | 1 | 60 | 0 | 1,260 | 16,547 |
| 37, signed, all three policies | 17 | 0 | 0 | 4,080 | 68,969 |
| 38, signed singleton or best blocks | 1 | 60 | 60 | 1,260 | 16,507 |
| 43, signed batch | 9 | 8 | 12 | 2,355 | 37,211 |
| 43, signed singletons | 1 | 60 | 60 | 1,259 | 16,347 |
| 43, signed best blocks | 1 | **28** | 60 | 1,259 | 16,347 |

The old restart menu is frozen. Every option leaves the same state, so the cheapest feasible step can be chosen independently. The same policies win for either gate objective on this stream. Allowing a different graph order, fusing changes algebraically or imposing a bit-level memory charge could change the thresholds.


## What are the new deep connections between the recurring lines that the past campaigns revealed?

For XXVI, I would keep all eight lines and use the following transfers in both directions. The goals below are proposals. The proofs above concern the present inputs and alphabets.

1. **Order probes, currents and Fox H.** The same balanced 23 rows see every equal content by a positive Newton expansion. The [Fox H cone calculation](campaign25_math.md#fox-h) independently proves nonvanishing by positive coefficient interpolation on seven pairs of triangles. Transfer that subdivision to the four-letter multiplicity cones. After sorting, parameterize successive nonnegative differences, clear positive class denominators and seek one quota-balanced 24-cell cofactor per equality pattern with a positive expansion. Test each proposed formula on independent larger contents and preserve the sharp equal-content obstruction. In reverse test the Fox certificates on integer grids in local ray coordinates by Newton differences after clearing common factors. Require the previous real-cone bounds independently, since positivity on a discrete grid alone gives no such result. For the currents themselves, compare the local valuations of the factored cofactor and the signed gap with the minimum over other physical minors. Compute the missing integral directions after removing individual row content at two and three. Challenge each missing direction with both signs of $D$ and one additional marker position. Preserve the opposite outcomes modulo 11 and 13.
2. **Jets, witness menus and actual signed actions.** The 27-row prefix menu and the one-row nonlinear menu show that the requested output matters at least as much as the observation dimension. The 2,201 disjoint minimum-price mark cases show exactly where a feasibility-only test is too weak. Transfer the first failed degree to the marks deadline. First disclose only that degree and the next residue there, then minimize extra count questions for common optimal replacements on the actual colliding histories. In reverse use the price and replacement fibres as the jet output. Recompute common row clauses without asking to reconstruct the full series. Require an incompatible-history certificate for every extra row, including a triple if every pair has a common response. Test also the [two marked column](campaign25_digits.md#two-marked-columns) cases with incompatible optimal extensions at eight and sixteen, carrying every tied choice.
3. **Packing, RDIC and ordered measurements.** [RDIC](campaign25_digits.md#forty-row-controllers-with-a-restoration-deadline) finds 113 of 245 minimum supports preserving the full first-restoration decision. The other price profile has 22 first-choice and 180 common-recourse failures at zero regret even with disclosure. Apply the physical predicate and reset search to shared first and second policies after retaining $(2,15)$. On the other profile retain the fully disclosed impossibilities as controls. In reverse ask whether one context-selected replacement row restores agreement on these failures while keeping the same one-reset tree and charging for the row choice. Couple a tie flag to one count as in the marked current experiment. Check exactly when adjacent response spacings force a fifth fixed question. An information obstruction and a price disagreement have different remedies.
4. **Stock, Walsh and EML.** All 80 successful stock words need a returned $Q$, and every one in the tested traversal family has one of two algebraic repetitions. Search all legal interleavings of the shortest fork trees at 32 with both repetitions forbidden, then admit one consumed merge output and test 31. Preserve the exact service IDs and record the origin of each live occurrence. In reverse use the same origin convention for reordered Walsh updates and the signed plane programs, distinguishing a reused register from a fresh recomputation of the same expression. The two-map example reaches 20 simply by changing order. Seek a cap-37 lowered patch with one signed descriptor and verify the integer source on every cyclic start. If none exists for a fixed graph, supply a cut in its dependency order, then test whether the same cut excludes a proposed stock interleaving. Keep the exact $36+2k$ table for the old order.

## Reproduction

Run at repository root with the archived campaigns through XXIV available. The marks panel needs a C++20 compiler and builds its executable in a temporary directory. Stock independently reconstructs all 37,030 services and accounts for most elapsed time. The following commands preserve the delivered archive.

```sh
checkdir=$(mktemp -d)
for panel in jets witness packing marks pascal chiral stock eml
do
    python -B -m composition.campaign25 "$panel" --seconds "$checkdir/$panel-seconds.json" > "$checkdir/$panel.json" || exit 1
    cmp "$checkdir/$panel.json" "artifacts/campaign25/$panel.json" || exit 1
done
python -B -m unittest -v test_composition25_history
python -B -m composition.frontier
```

The eight deterministic reports were checked by byte comparison. The second stock run loaded an independently rebuilt full shelf from a temporary file before repeating the selector and feasibility checks. The archived driver itself needs no such file. The tests include jet sizes beyond the original sample, direct enumeration of finite pooled fibres, every physical tree path, mixed signed requirements, literal pair counts, independent checking of the Newton polynomial at multiplicity 91, a signed current at multiplicity nine, occurrence provenance and the full width-eight partition census.
