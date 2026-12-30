# Windows, direction and actual damage in LVIII

[Predictions](fiftyeight/horizons.md) · [Geometry of Context](context/README.md) · [Prior conventions](campaign57_horizons.md) · [Integer and frequency results](../artifacts/campaign58/horizons_integer.json) · [Calendars and certificates](../artifacts/campaign58/horizons.json)

## A finite criterion for toll stability

Keep the [receipt problem](campaign57_horizons.md#purchases-on-the-actual-receipt-graph). For a finite set of decisions $a$ and independent nonnegative counts $x_j$, let the score be
\[
           A_a(x)+N^{-1}B_a(x)
\]
for fixed rational affine functions. This permits any *fixed* quota on purchases by deleting ineligible masks. It covers the whole receipt graph when each unit can be pumped independently through a neutral hub and every other receipt pays a fixed nonnegative integer combination of those units. Require either all winners or the first in a fixed priority. Count the states of a deterministic machine answering on every prefix. Use the same tie rule throughout.

**Theorem.** For all sufficiently large $N$ these state counts are uniformly bounded exactly under the following condition. For each column $j$, the possible values of $x_j$ are bounded on the region where at least one reported lexicographic winner fails to have the largest lexicographic slope in $j$. Compare $(A,B)$ in that order. The empty bad region passes. In particular a common maximizer of the column slopes is necessary and can be insufficient.

To prove necessity, bounded state counts allow only finitely many output languages. Every single history stabilizes to its lexicographic answer. Thus from some $N$ on the entire language must be the same, since every language occurring infinitely often agrees on every history. Pump column $j$ from the hub. On every such ray the lexicographic answer eventually stops changing by affine comparison. In the finite machine any cycle therefore has constant output along this ray. The state bound itself bounds the transient **independently of the other counts**. Fix a sufficiently large $N$ preserving the slope order. A winner after this transient without the best slope would eventually lose on the same ray, a contradiction.

Conversely clip each count once it exceeds the bound for that column. From there all winners have maximal slope, so the lexicographic answer stays fixed on increasing the count. Choose $N$ large enough for the finite box of clipped corners and all slope comparisons. Every extension beyond a clipped face adds at least as much to each of its winners as to any other decision. All winning ties are preserved. The clipped counts together with the last site therefore suffice. The criterion is effective. Clear denominators in all lexicographic comparisons, split their finitely many disjunctions, and ask integer feasibility and boundedness of $x_j$ in each polyhedron. In a nonempty integer cell an unbounded rational recession ray can be multiplied to an integer one and added to an integer point.

* The [physical check](fiftyeight/_horizons_rights.py) reconstructs the six units of the mixed menu and its neutral site 6. With fees $(2,1,1)$, any unlimited repetition of $X$ beyond the initial fee gives the lexicographic winner B. Its slope is $(1,-1)$ against $(1,0)$ for A. The exact switch at $N$ diverges despite the common best mask ABC. With zero fees every winning mask already has best slope in each present column, so clipping at **one** suffices.
* On the series alphabet without $X$, every required bundle earns at least $1-1/N$. More than eight repetitions pay strictly more than all fees at $N\ge2$ even for the full bundle. Its omission then loses against adding the bundle. This is the bounded control. The better prior stabilization threshold still applies.
* On either full alphabet with quota one or two the pure A, B and C units have no common maximizing mask. The all-large corner fails for any fixed sufficiently large $N$ as well, so finite exact observation fails already there. Quota zero is trivial. **One physical inventory kind** is a different restriction. It allows just C and zero with hub 2 and is stable. Removing access to a neutral reset on an arbitrary graph can invalidate the necessity argument.

## Minimum depth for a second temporary block

The [earlier construction](campaign57_horizons.md#quotas-eligibility-and-temporal-repair) has gap growing with depth but gave no advantage for two temporary blocks over one. Work with provisional initiation. The early assignment uses each layer once, late-to-late filling is free, the final assignment uses each layer three times and after every swap we must keep at least one of every layer. Equality modulo $3^d$ counts as blocked. No cap applies before the first swap.

**Depth three is first.** For depth at most two an optimal unconstrained endpoint path can be put in the following form. Fix the two ends and consider the nontrivial cycles of positions transporting the destinations. A cycle with two late positions can be shortened in transposition distance by a free split at those positions in the initial assignment. An optimum thus has at most one late position per cycle. It uses at most $d$ swaps, because a cycle of length $l$ then spends $l-1$ against at least that many early positions. For distance zero or one the claim follows. At distance two, two independent swaps or one three-cycle remain. In the three-cycle any desired single edge can be installed first. Three unaffected edges stay correct, hence at least one of the two layers has its floor, and the first swap can install a missing layer if necessary. Only one of the two remaining unresolved edges can be blocked if the other is guaranteed nonblocked. To see the precise choice in this case, index the cycle so that positions 1 and 2 are early and 3 late and the desired destinations are $(y_2,y_3,y_1)$. Swapping 1 with 2 leaves position 3 unchanged and could leave two blocks. Swapping 2 with 3 installs the second target, leaves 1 early and has at most one block. Swapping 3 with 1 likewise retains position 2. If the untouched three are all one layer, **all three** target edges in the cycle must be the other layer. Either of the latter swaps works. For two disjoint swaps both pairs contain an early position. The two untouched edges cover one or both layers. If one is missing choose a pair creating it first. Only the late member of the other pair can remain blocked.

Now use
\[
 X=(1,3,9\mid0,0,0,0,0,4),\qquad Y=(2,6,18\mid0,0,0,7,3,13)
\]
with distinct positive lifts modulo 27. Identity on the early entries is legal. No zero can go to zero at termination. Exactly one of the four nonzero left entries meets a nonzero right entry. When all ten nonzero ends are counted separately by valuation the counts are $(5,3,2)$. Replacing two ends by their common edge must take two units from layer zero and add one at layer two. The unique pair is $4\to13$. All three early positions therefore change to late zero destinations and any optimum of three swaps must exchange each early entry directly with a late one. The 4 must then already hold 13, forcing **three** initial $0\to0$ blocks. A first swap on that shortest path removes only one of them.

With allowance two start from the displayed identity and exchange the three early entries with the three blocked ones successively. With allowance one first interchange the final slot and the first blocked slot in the free initial filling. Exchange the three early entries with the other two blocked slots and the final slot in order, then exchange that slot with the first formerly blocked slot. The [replay](fiftyeight/_horizons_dates.py) checks every floor. The two distances are **three and four**.

At arbitrary depth there is also a sharp feasibility boundary for the question asking for a largest gap. Take $X$ early $3^i$, $Y$ early $2\cdot3^i$, $0\le i<d$, then $2d$ late zeros on the left and $d$ zeros and one of every $3^i$ on the right, with distinct positive lifts. Every free filling starts with $d$ identical blocks. An exchange removes at most one, so at $B<d-1$ the provisional distance is infinite although the endpoint distance is $d$. At $B\ge d-1$ the $d$ direct swaps attain it on this family. Thus **without a finite-path hypothesis** the worst gap is already infinite for depths at least $B+2$. The [earlier growing finite-gap construction](campaign57_horizons.md#quotas-eligibility-and-temporal-repair) and the present depth-three finite witness remain informative under a feasible-path hypothesis.

### All physical orders and a shared deadline

The [dated checks](fiftyeight/_horizons_dates.py) use the same actual visit tapes from $6i+3$ in the two cells 23 and 53 modulo 81. Assign all 24 permutations of the four orders, both role priorities and both physical sort orders. Free greedy inclusion keeps earlier commitments. On a shortage each reassignment is checked by the [dual price](campaign57_horizons.md#two-active-cells-on-the-physical-tape) on every eligible old group. A separate mandatory repair of one trit has one write due at public date $j$. For summed reassignment costs $a_i$, permit $b_i\le\min(a_i,w)$ already chosen assignments to remain in reserve until the next boundary, $b_0=b_4=0$. Minimize
\[
                 \max_i\{a_i+b_{i-1}-b_i+[i=j]\}.
\]
The extra trit cannot be postponed or impersonate an eligible assignment. The archive orders the no-repair row first then the four deadlines, each with $w=0,1,2$.

At 1324, latest first and role 1 first, the actual two lists are $(0,0,15,0)$ and $(0,0,16,0)$. A third-date repair gives **32,31,30**. At the other three deadlines the entries are **31,30,29**. Over all 96 orders and policies the reservation of two places improves the third-date bill in **33**. If the installation may anticipate all arrivals at no cost, restrict any of the attained final assignments to the prefixes in that order. It retains all physical eligibility and eliminates every assignment write, leaving only the independent repair. Thus the price requires a commitment date.

## Two deaths in one annular installation

Keep the [24 narrow annuli](campaign57_slopebasis.md) on the same integer lattice of rank 22, over all rotation starts. The [new calculation](fiftyeight/_horizons_annuli.py) gives **five additional slopes necessary and sufficient** for any two withdrawn readings when keeping the original 24. One optimum adds
\[
                          35,\ 45,\ 39,\ 44,\ 34.
\]
The total of 29 measures this prescribed extension only. Full redesign might cost less. Every additional annulus costs both of its endpoints on each measured start.

For the proof use the 75 nonzero slopes in the [original menu](campaign56_radiallag.md). If an added slope is erased, the 24 already tolerate any other loss. Otherwise order the two missing slopes as $i<j$. Delete $i$ and use the old integral generation certificate on the remaining 23. Let its primitive relation be $r=(g,-d)$, where $d$ is the signed determinant of its chosen square and $g$ contains the signed coordinates of the extra row times $d$. Losing $j$ leaves a cyclic quotient of order $|r_j|$, every such order here nonzero. Express each candidate $v$ as an integral combination of the 23 by the earlier Bézout calculation. Its coefficient $c_{jv}$ on $j$ is well defined modulo $r_j$. Any family $T$ of new slopes suffices iff
\[
                       \gcd(r_j,(c_{jv})_{v\in T})=1
\]
on all 276 pairs. Replay checks these gcds on the proposed extension.

For a finite exclusion, start a clause for each still indistinguishable group of prime divisors of $|r_j|$. Split the representative value $d'$ by $a=\gcd(d',c_{jv})$, taking as the second part $d'/a$ with all common divisors with $a$ removed by repeated gcd. Exactly the second part acquires index $v$ as a possible repair. Continue through all candidates. Discard clauses containing another and branch on the least selected index of an unhit clause in the index order, forbidding previously skipped elements of that clause. Every possible repair must appear in one branch. The recorded trees up to four additions visit 13, 160, 1,590 and 15,230 nodes. None succeeds. The fifth tree reaches its witness on visit six.

### Two specific requests on the same population

On the last axis at fourteen bits and the [665-record representative](campaign57_supply.md) at fifteen, the proposed 36 gives $(0,-21)$ and fails both tests. Slopes **69,79,109** each give an integer unit on the former and a unit modulo 21 on the latter. Buying 69 and 79 before learning which request or which one loss occurs is optimal by the trivial two-address bound. The unmodified 24 include just one of these common direct witnesses. A combination of slopes and a direct unit have different physical costs.

Two actual lost records are different. On both orbits of pair $i$ buy $m_i+2[m_i>0]$, with $m_i$ the maximum absolute demand across the requested signed diagrams. This is necessary by concentrating both losses on that orbit and sufficient by choosing the response afterward. Keeping the 665 diagram fixed gives **853 per side** for the generator and last axis, or **928** when the other named axes are included. Both sides are stocked before disclosure. The [ledger](../artifacts/campaign58/horizons_integer.json) gives minimum spare counts after insurance against all 113 orbit pairs and real purchases with every scalar shortcut replayed on the bands at 7,168 (centre 1) and 8,192 (centre 2). The charges are for alternative requests.

At date $q+7$, $q=v_2(4r/7)$, the four bands beginning at 4,096, 5,120, 7,168 and 8,192 have signed margins $-5,-10,-31,8$ for the original 1,029 lift and $7,3,2,3$ for the insured fixed 665 lift. The insured all-axis margins are $7,2,2,3$. Both centres agree. The first three older deficits disappear at $q+8$. The improvement to $q+7$ survives two real losses even with the late unit. At every earlier date the [missing pair 191,253](campaign57_supply.md#motion-and-true-observation-dates) still excludes every generator. Adaptive selection of a different generator after two losses could cost less than this inventory.


## Centred integer data on new bands

Use every label of radii 7,872 through 7,878 and 8,772 through 8,778 at centres 1 and 2. Compare the original first eight and the previously fixed scaled panels from 5,632 and 6,400 in band order. For each retain the same translation by 0.01 and immediate successor panel. The [calculation](fiftyeight/_horizons_waves.py) uses the [same half-integer explicit-formula response and wheel correction](campaign57_waveinside.md). The six columns of each result row order **fixed, fixed translated, fixed next, scaled, scaled translated, scaled next**. Gains are $(2\langle y,z\rangle-\|z\|^2)/\|y\|^2$ for the response $z$ without fitting a multiplier.

Only the two additional intervals are sieved site by site. To evaluate the starting $\psi(x)$ maintain counts and sums of $\log j$ from 2 through each distinct quotient $\lfloor x/i\rfloor$. On processing a prime $p$, for all $v\ge p^2$ remove the entries $pj$ where $p\le j\le\lfloor v/p\rfloor$ survived earlier stages. The removed sum is the previous sum difference plus $\log p$ times the count difference. The quotients are closed under this operation. Add the prime powers afterward. The initial log factorial uses direct small sums and Stirling through inverse seventh order for $v>64$ with extended precision arithmetic. Independently close the count and cumulative sum at both right endpoints. Counts agree exactly and the larger discrepancy in the unscaled sum is below $2\cdot10^{-10}$. This is a numerical check.

Remove each eighth-arc mean. Then remove all arc by residue mod 30 means. Finally remove the centred linear position within each such cell from both fields. The prime-site measurement is $\log n$ on primes minus the original wheel baseline, with the wave step weighted by that wheel. Retain the whole population and the odd population separately for that measurement. For exact admissible randomizations in each partition reverse an arbitrary subset of ordered cells. Reversal preserves the span removed, including the linear trend. The Cartesian product of binary choices gives exact conditional extrema by summing the smaller or larger of each pair of inner products. Its exact variance is the sum of squared differences divided by four. The calculations of these expressions use floating point. The eight saved rows are actual gain, fully reversed gain, inner product, squared forecast norm, least and greatest permuted inner product, variance and squared target norm. This is a conditional control only, with no assertion of a random prime model.

Here are cumulative gains at centre 1. Removing the 240 means instead of eight does not change any displayed sign or the two winners. Centre 2 has the same signs.

| First radius | Detrending | Fixed | Fixed next | Scaled | Scaled translated | Scaled next |
|---|---|---:|---:|---:|---:|---:|
|7872|Means|0.000438|0.000295|0.000301|0.0000322|−0.000953|
|8772|Means|0.000122|0.001157|−0.000406|−0.000321|−0.000295|
|7872|Plus line|−0.0000000115|−0.0000000257|−0.0000896|−0.0000488|0.000138|
|8772|Plus line|−0.0000000486|−0.0000000070|0.000104|0.000103|−0.0000301|

The old scaled failure persists with a sign reversal between the bands. The **fixed** forecast does improve on the eight means on both bands, contrary to a blanket prediction of failure. Its gains largely depend on local slope and the successor wins decisively on the second band. Conditioning on that slope reverses both fixed signs. In the odd site experiment after detrending, scaled gains are $-4.33\cdot10^{-9},1.34\cdot10^{-9}$ at centre 1. The successor is positive on both. These outcomes do not justify identifying an intrinsic spectral frequency from the gains.

### Detecting the ambiguity on actual labels

For odd $r$, use the [mixed chart graph](campaign57_horizons.md#a-hidden-centre-on-the-very-same-labels). Every edge joins a centre-1 slot $t$ to a centre-2 slot $u$ on opposite halves. The physical indices in centre-1 coordinates are $t,u+1$. If $T$ is the signed incidence on centred cells and $A$ the corresponding incidence on physical labels, project onto $A\ker T$. The latter has full cycle dimension by the earlier forest proof. The data list the prime-bearing addresses and the squared norms of the projections of the log-prime field, first raw, then centred separately in the two charts.

* At 7,875 the new dimension per side is **five**, against zero at 7,873 and 7,877. The four raw energies are approximately 373.614, 140.106, 140.107 and zero. The last becomes 0.1054 when centred at 1.
* At 8,775 it is **seven**, against zero at 8,773 and 8,777. The four raw energies are approximately 420.231, 229.218, 143.262 and 296.077. All remain positive in either centring.

There is an exact nonvanishing check on the explicitly predicted parallel cycle. Its two positive positions are $r/5,r$, and the negative-chart partners give physical positions $1-2r/3,1$. At 7,875 on zero-based side 1 only position 1 of these four is prime. At 8,775 on side 1 three are prime. Independent prime logarithms cannot cancel with nonzero integral coefficients. The energy measures response in ambiguity directions, **without** assuming that the actual arithmetic field is itself ambiguous.

The ordinary fourth phase $((r+it)/(r-it))^4$ and any processing of those folded phases miss all these cycles. Retaining the argument's half-side with each phase, or using the unfolded phase, splits every edge before aggregation. This supplies a complete replacement for physical cuts under that stronger instrument. Merely retaining the number of visits in each half does nothing, since those sums are already imposed. A whole winding count with the same value for both fields supplies no new field measurement. The comparison leaves open a cheaper physically implementable partial unfolding.

## An unknown repair budget on the Niven clock

Keep the [three clients and true clock](campaign57_nivenwalk.md#arbitrary-damage). Now postpone both the client and the required distance $h=1+L+2E$, promised in $M\le h\le H$ with $1\le M\le H$, $H\ge2$. Here $M,H$ are lower and upper distance bounds. Stop at $6H-3$, with one transmitter per tick. Put $s_h=\lfloor h/2\rfloor$, $r_h=h-s_h$, let $U_j$ denote the $j$th positive tick coprime to six and $Q_i=6i-3$. The last free disclosure is just **before**
\[
                         \min(U_{s_H},Q_{s_M+1}).
\]
The optimum worst excess at that next tick is one except when the Q bound arrives first and $M$ is even. In that case the excess is exactly $a+b-c$, which is one at odd multiplicity and $v_2(k)+2$ at even multiplicity.

Indeed the action at $H$ needs $C$ at every Q, while point at $M$ can afford only $s_M$. Any U purchase in the common prefix violates an optimum of either point or action. Both at $H$ can leave only $s_H-1$ odd dates blank. Until the indicated bound, purchase $C$ on all Q and nothing else. With $w\le s_H-1$ skipped U, the remaining $2H-1-w$ U suffice for $2r_h$ purchases of A and B. The total occupied odd dates for both are $3h-s_h\le3H-1-w$. Assign the remaining C to Q and D anywhere odd after disclosure. Point omits D. Action fits its remaining C on Q and all D on U.

If U arrives first, the [earlier one-unit repair](campaign57_nivenwalk.md#arbitrary-damage) works for $H$. For even multiplicity skip this U. The single extra blank still fits every smaller height. For odd multiplicity take A there. At any height action can replace one C by A and B at cost one since the purchased count of C is at most $s_h<h$. There is room for B and all D using remaining U and one unused Q. For point and both the new A is a required purchase.

If Q arrives first and $M$ is odd, take C there too. Whenever a client needs only $s_M$ of those C (necessarily at $h=M$), replace a B by this C, which preserves the three point inequalities with excess $c-b=1$. For even $M$ omit the last C of the prefix and buy A at the first U instead. Each action can replace one C by A and B since $s_M\le M-1$. There are at least $H+2$ U after this prefix. For both, the early A compensates the blank at Q, so all capacities above remain sufficient. Conversely skipping any prefix Q forces action at $H$ to pay at least $a+b-c$. Taking all those C forces point at even $M$ to pay for excess C, since $i+j\ge M$ and $l\ge M/2+1$. The lower bound for $l=M/2+1$ is $c-(b-a)$, still at least $a+b-c$, and further C cannot lower it. This proves sharpness. The [finite check](fiftyeight/_horizons_turns.py) extracts the actual U and Q prices and checks the stock inequalities through $H=26$ at precisions 0,1,5. At $M=2,H=10$ the Q bound is tick nine. At precision five the new excess is seven, in contrast to the previously fixed height's one.


## Nonuniform growth at the interlaced clock

The [earlier bound](campaign57_armlimits.md) let the stretched width tend to infinity at **fixed** carrier. There are two issues if the carrier changes. The number of terms in a raw trace expansion can grow without bound. Also a nonalternating pattern of widths can move changes to different spacings.

**The first obstruction disappears uniformly, and a four-arm reflection still cannot beat the earlier limit even with arbitrary bounded width offsets.** More precisely take the two-width contracts there with arbitrary varying even raw lengths $L$, or the following larger reflection contract. Write an outer sign word in four equal arms of length $h=L/4$. Each column across the arms is unanimous or balanced. Flip all unanimous columns for the other word. At date $j$ in every arm use width $m+d_j$, $0\le d_j\le d_*$ with fixed $d_*$. Modulate with the global alternating sign and insert the compulsory 3 at each step as before. Require the stretched power match and matched counts of windows through $e+1$ outer letters, $e=2m+O(1)$. Put $M$ for the stretched outer length. The normalized gap at $w=2e+2$ has limsup at most the earlier $L_*$, and at its predecessor at most $L_*/\alpha$, in each metric. This covers arbitrary growth of $h$ with $m$. Equal clock counts are an explicit hypothesis, so changing a width in a way that exposes an earlier distinction is outside it.

### A uniform logarithmic expansion

Use the [transfer matrices and constants](campaign57_armlimits.md#trace-calculation-for-every-fixed-carrier) $\alpha,K,\delta=1-K^{-2},\theta=-\alpha^{-2}$ evaluated in a neighborhood of the metric's limiting parameter. The change indicator on raw dates is $I$, with sum $s$ and density $p=s/L$. Consecutive changes are separated by gaps $g_i$ in stretched sites. The outer product is conjugate up to cyclic order to a product of $H^{g_i}J$, $H$ diagonal in the chosen eigenbasis. Divide each factor by $\alpha^{g_i}K$. Writing $t_i=\theta^{g_i}$, the normalized matrix is
\[
           \begin{pmatrix}1&u\\v t_i&-t_i\end{pmatrix},
                  \qquad uv=-\delta.
\]
Use the slope recurrence $x_i=t_i(v-x_{i-1})/(1+u x_{i-1})$, indexing in the order of application. With $\epsilon=|\theta|^m$ the maps preserve $|x|\le C\epsilon$ for large $m$, with derivative $O(\epsilon)$. Choose the cyclic solution by contraction. The first coordinates multiply by $1+u x_{i-1}$, the dominant eigenvalue since the other eigenvalue divided by this one is the derivative of the projective product. Consequently
\[
 \log\rho=M\log\alpha+s\log K+
 \sum_i\left[-\delta t_i-\tfrac12\delta^2 t_i^2+
                         \delta(1-\delta)t_it_{i-1}\right]
            +O(s\epsilon^3).
\]
Indeed $x_i=v t_i-(1-\delta)v t_i t_{i-1}+O(\epsilon^3)$. All constants are independent of $s$. Differentiation costs $O(m)$ per remainder uniformly, since $\sup_{g\ge m}g|\theta|^g=O(m\epsilon)$ and the derivative recurrence has the same contraction. The case $s=0$ has no correction.

For each $r<3m$ let $B_r$ count single gaps of width $r$, and $A_r$ neighboring pairs of combined width $r$. Signed impulses are half the differences of successive stretched signs **before** modulation. At lag $r$ the correlation sum of impulses is $-B_r+A_r$, since a third gap costs at least $3m$. Use cyclic occurrences, with repetitions over a boundary allowed. Equal powers imply equality of these sums by taking differences on both indices. For $r<e$ the window counts determine the gap and pair counts separately, as the two end changes use an outer window of $r+2$ letters. For $r<2m$ pair counts vanish anyway. It follows that
\[
        \Delta\log\rho=-\delta^2\theta^e
                   \sum_{e\le r<3m}\theta^{r-e}\Delta A_r
                          +O(L\epsilon^3).
\]
Terms from $t_i^2$ differ only above the retained order. For cyclic powers in the varying-width case, the equal ordinary powers follow directly from the reflection commuting with the one-site shift of the equally stretched arms, before modulation. For the two-width contract keep equal stretched powers and the raw match as in LVII. At the single possible unequal two-step spacing $e$ the sum reduces to $\Delta A$. This also explains why knowledge of all the neighboring-product powers kills the entire leading contribution. The unsigned change indicator is affine in the neighboring product and has correlation $B_r+A_r$ at these lags. With both signed and unsigned correlations one recovers **each** count separately.

### Why offset choices cannot raise the leading bound on four arms

For a fixed phase $j$ consider the product of three consecutive change bits. It depends on four successive signs in that phase and the next three, with the cyclic shift of arm index when crossing the seam. After expansion the constant and all pair terms agree on summing over the four arms by the orthogonal reflection. The quartic coefficient is $1/8$. The four-sign product can change its sum only with an odd number of unanimous columns. Three unanimous columns against one balanced give zero. In the remaining case the three balanced columns must be of the three distinct types up to sign, since they are the three nonconstant columns of a four-by-four Hadamard matrix up to sign. Thus the four columns are mutually orthogonal. The difference in the sum of triple indicators is at most one in magnitude. In particular at the middle transition of any contributing phase exactly two arms change sign and two do not.

The combined width for that phase is common across the arms. Even if opposite differences align through opposite parities of the widths, the sum of absolute contributions is at most $\min(s,L-s)/2$. Distinct phases charge distinct middle transitions. Hence
\[
 \frac1L\left|\sum_{e\le r<3m}\theta^{r-e}\Delta A_r\right|
                 \le\tfrac12\min(p,1-p).
\]
The same bound for the two-width contract follows from the earlier raw overlap inequalities. Since $M/L=m+O(1)$ and $e=2m+O(1)$ the earlier address zero shift $-2p\log K/(e(7+\beta))+O(e^{-2})$ is now uniform by the recurrence. The finite-width derivatives of the normalized pressure are bounded away from zero there. Substituting the displayed weighted count in place of $q$ into the [two limit formulas](campaign57_armlimits.md#two-metrics-and-both-parities) incurs an additive $o(1)$ uniformly, including when that count vanishes. The maximum bound is at $p=1/2$. Taking the earlier sharp witnesses in this family attains the limiting supremum. This does **not** control the unrestricted problem with dense changes, unbounded offsets or unrelated sign words. The [checks](fiftyeight/_horizons_ring.py) include varying $L$ and widths together and two period-four offset sequences. They measure closed families. A finite or periodic trajectory by itself still has dimension zero.


At $(b,m)=(2,3),(4,6),(6,9)$ the signed normalized plane gaps are $0.0127024,-0.0540663,0.0661602$. The address gaps are $0.0022081,-0.0093972,0.0114980$. The magnitudes divided by their own leading estimates decrease from about 1.145 to 1.053. For the length-64 carrier and offset patterns $0011$ and $0002$, the two-step count polynomials in $\theta$ are respectively $2+6\theta+\theta^2$ and $6+3\theta^2$. The limiting plane estimates are $-0.0055457832$ and $-0.0337644569$. Measurements at width nine give $-0.0055457842$ and $-0.0337644689$. The address estimates are $-0.0009768288,-0.0058645519$, compared with $-0.0009771842,-0.0058661095$ there. These are numerical checks. The uniform argument handles increasing widths independently of them.

## Which frequency has been lost, and where?

The [frequency certificate](fiftyeight/_horizons_freq.py) retains the [LVII common optimum and both separate optima](campaign57_commonlist.md). Work at the limiting site placements $x_i=8i+v_i$, $i=0,\ldots,7$, with offsets 1,2 at positions $(2,4)$ or $(3,5)$. The displaced choices change a single position by $+1$ or $-1$. Install before hearing the placement, displacement or lost frequency. First allow all three to be disclosed before decoding.

For each of fourteen noncrossing diagrams use the integer coefficients of $\prod_{(i,j)}(X^{x_i}-X^{x_j})$ grouped by exponent. All relevant degrees are below 257. At root 195 modulo 1543 the frequency evaluation has exact order 257. Each nonzero minor there certifies the corresponding complex cyclotomic minor. On each row a known common phase relates the evaluations to the real sine products. For list $I$ define $R=A A_I^{-1}$ in that residue field. A spare with all 14 entries nonzero in its row covers any one loss, even a loss of the spare. Two such spares with every two-column minor nonzero cover two losses. The row-count bound is sharp in all the following cases.

| Installed fourteen | One spare | Two spares | Certified single spares at nominal sites |
|---|---:|---|---:|
|Common|1|1,9|112|
|Optimized for $(2,4)$|1|1,2|113|
|Optimized for $(3,5)$|1|1,11|114|

Each displayed choice works on **all 26** full-rank placements among the 34, including the two nominal ones. It also recovers before one later coefficient request, since it recovers the full fourteen. If one input coefficient is prescribed zero, dropping the corresponding column leaves an injective map there. These exact rank checks give no price for noise or positional error on a finite spiral.

The other **eight** choices fail even with every frequency available. For $(2,4)$ they are $(2,-1),(3,1),(5,-1),(5,1),(6,-1)$ in site, shift order. For $(3,5)$ they are $(3,-1),(4,-1),(6,1)$. The two cases undoing the smaller original displacement have rank twelve and the other six have rank thirteen. Rational null vectors in the [archive](../artifacts/campaign58/horizons_integer.json) witness the failures before any modular reduction. For example reversing the shift at site 2 in the first placement identifies diagrams 3 and 7 (zero-based). A **common translation** of all sites has no effect on any real sine product.

### Keeping the origin hidden

The two nominal coefficient tables have equal total site sum, so exactly the same common phases. Their horizontally concatenated integer table has rank **18**. The first null relation already identifies diagram 5 in placement $(2,4)$ with diagram 1 in $(3,5)$. These are distinct positive single-diagram populations. All frequency observations together cannot reconstruct the coefficient vector without some extra context.

If only the complete frequency response is requested, the price with one known loss is **19**. Append $1,2,3,5$ to the old common list for rank eighteen and take 7 as spare. The same row test works on independent columns. Fewer than eighteen surviving readings leave a nonzero vector in the sum of the two placement images invisible. Writing it as the difference of one vector in each image gives two possible truths with identical paid reports. This lower bound allows arbitrary signed real populations. A single disclosed nominal origin bit drops the price to fifteen for full coefficient recovery. Thus a change in timing and a change of position have sharply different effects here.


## Splitting a primitive class into two new labels

Use the middle unsigned incidence kernel $K_{2r}$ on $r$-subsets of $2r$ labels. A vector belongs to $K$ when its sums over supersets of every $(r-1)$-subset vanish. Thus all lower sums vanish too by summing and dividing. Complementary entries satisfy $x_{S^c}=(-1)^r x_S$ by inclusion and exclusion over $S$. Use the coordinates containing label one as representatives, with the ordinary dot product. Restoring both halves doubles every inner product and leaves the projector unchanged.

There is an exact denominator theorem at **all sizes** under the following support transfer. Add two fresh labels $u,v$. A vector $y$ on the old middle level embeds as $Ly$ by using $+y$ on old sets joined to $u$, $-y$ on those joined to $v$ and zero elsewhere. Transfer a support $S$ by permitting exactly these two extensions of each permitted set. The new restricted kernel is precisely $L K_S$. Indeed at an old middle set the one-step sum forces the two coefficients to cancel, and a sum containing one new label imposes the old kernel condition. Also $L^t L=2I$. In representative coordinates the transpose on the full kernel is the difference $x_{Tu}-x_{Tv}$ and lands in the old kernel. The inclusion equations containing both new labels cancel in this subtraction.

**The transpose is integrally onto the old kernel.** An integral basis is given by the square-free coefficients of the polynomials
\[
                        \prod_{(a,b)\in P}(X_a-X_b)
\]
for the noncrossing perfect matchings $P$, smaller endpoint first. Each such vector is in the kernel by cancellation. The leading support consisting of all left endpoints determines the matching, by pairing each new right endpoint to the most recent unused left endpoint. All other terms are later in lexicographic subset order. Hence there is a triangular unit minor, still in representative coordinates. The count equals the Catalan number $\binom{2r}r-\binom{2r}{r-1}$ by the left-endpoint prefix condition and reflection at the first violating prefix. This is the kernel dimension. Indeed if $D$ removes a site and $U=D^t$ raises a set, $DU-UD=(2r-2j)I$ on level $j$ by counting, so $U$ is injective at level $r-1$ by the inner product. The unit minor gives integral spanning. Finally replace one matched factor $X_a-X_b$ by $(X_a-X_u)(X_b-X_v)$. Taking the coefficient at $u$ minus that at $v$ gives precisely $X_a-X_b$. The extension may cross, which does not affect its cancellation.

Let $P_S$ project orthogonally to the old restricted kernel. The new projector is $L P_S L^t/2$. For both unrestricted integral inputs and full primitive integral inputs the **least denominator doubles** whenever this subspace is nonzero. Surjectivity gives exactly half the old image, embedded by $L$. If the old denominator is even, an output coordinate with its maximal dyadic denominator forces one more factor two. If odd, a nonzero primitive integral vector in $K_S$ with at least one odd entry projects to itself and gives the new factor. The existing odd factors survive. In contrast on the smaller input set $L K$ the old denominator is unchanged.

This sends the [seven-edge supports](campaign57_horizons.md#twenty-coordinates-integer-recovery-and-orthogonal-projection) to two supports with fourteen complementary pairs each among 35 at eight labels. Each primitive intersection still has dimension two. Mask 127 now costs **12 ambient and 4 primitive**, mask 223 **30 and 10**. The [replay](fiftyeight/_horizons_ring.py) computes the Gram determinant, the two image denominators on every nontrivial old support orbit and individual attaining inputs at the two test masks. Both inputs are eight-label signed transversals, with sixteen coefficients $\pm1$ in the full 70-vector. Adding a unit baseline everywhere to each positive and negative part gives two strictly positive populations of mass **78 each**, with identical triple and all smaller marginals. The scaled output maxima and absolute sums in the ledger use representative coordinates and exclude that baseline. This is a restriction on physical supports, with no free choice of a new linear receiver on the Catalan diagrams.


More generally, all **nonzero Smith factors of the rational map** halve, in either domain. Here divide the Smith factors of one integral multiple by that multiplier. The right transpose is a split surjection of free abelian groups in each domain, and the left embedding a split injection into the output lattice. In adapted integral coordinates the new matrix is the old one divided by two and extended by zeros. Thus the joint primitive price over all transferred six-label supports is exactly **120**.

For arbitrary complementary supports at eight labels take any integral basis $X$ of the restricted kernel in columns and use the fourteen noncrossing diagrams in $C$. Write $G=X^tX$, and let $E$ be the exponent of the finite group $\mathbb Z^d/G\mathbb Z^d$ in dimension $d>0$. The exact primitive price is the exponent of the image of $X^t C$ in this group. In particular cancellation at a prime $p$ dividing $E$ occurs exactly if
\[
                (E/p)\,X^t C\ \subseteq\ G\mathbb Z^d
\]
columnwise. To see the test, the restricted kernel is saturated in ambient coordinates since all its equations are integral. Thus $X^t$ takes unrestricted input onto the whole coordinate lattice and integrality of a projected vector is equivalent to integrality of its basis coordinates. Those coordinates for input $Cz$ are $G^{-1}X^tCz$. Equivalently, one can decide each prime loss by a modular test on the last rows of the Smith decomposition of $G$. No enumeration of input populations is needed. This is a finite criterion for all supports and an explicit price theorem on the transferred family.

For 127 and 223 the attaining input is diagram 1 in zero-based order. Their restricted Gram determinants are 48 and 60 and their primitive scaled output pairs (maximum, sum of absolute values) are $(1,8)$ and $(2,16)$ on representatives.

### A first nonintegral coordinate receiver

Can the cheaper operation of merely reading fourteen coordinates also lose an integral direction at eight labels? The initial [panel](../artifacts/campaign58/horizons.json) greedily selected 14 independent rows of $C$ in 500 orders at seed 58004. None lost rank modulo two. A second search reversed the problem. Choose a nonzero binary kernel word from the diagram span, and ask whether its **zero positions** carry an entire rational basis. On such a basis that word vanishes in characteristic two. The [structured test](../test_composition58_horizons.py) verifies this witness, using zero-based lexicographic order on the 35 four-subsets containing the first label.
\[
                 I=(0,1,2,3,5,6,7,9,15,16,21,23,27,29).
\]
Here $|\det C_I|=2$. In contrast at six labels an invertible five-read panel leaves a five-edge complement with nonsingular unsigned incidence on five vertices. Its components must be odd unicyclic by leaf elimination, hence there is just one. Its determinant has absolute value two. This is also the full unsigned incidence index, since all column sums are even. Projection of the kernel on those five readings is therefore onto the integer lattice. At four labels the three entries sum to zero and at two there is only one entry to read. Eight is the **first** failure.

At eight put $R=2C C_I^{-1}$. The first column is a signed primitive input with paid responses $2e_1$, maximum 3 and absolute sum 30. Its odd entries exhibit the failure and its 70 entries after restoring complements give two positive populations of mass 100 each after the unit baseline. The true coordinate inverse has maximum $3/2$, absolute sum 149 and worst column sum 15. Given a replacement $t$ for position $k$ of $I$, the new determinant has absolute value $|R_{tk}|$. There are **223** integral one-row repairs. The least maximum, then sum, then worst column sum on these same inverses are **2, 140, 18**, attained by replacing 27 with 20. Recovering integrality raised the best possible maximum relative to the original rational inverse.

Against one deletion while preserving all of $I$, **one extra reading** (10) suffices rationally. Every entry of its row of $R$ is a sign, so it can displace any original. An integer linear receiver requires **two extras**. Losing the sole extra would reinstate the original obstruction. Rows 10 and 11 both have the sign property and attain this minimum. This last distinction is about having an integer matrix producing the answer, even when the response happens to belong to the correct index-two sublattice.

## Unequal dates for the two branch hints

Use the [LVII two-stream ternary correction problem](campaign57_horizons.md#two-deformed-branches-with-both-order-and-erasure-hints). Extend both actual charts, $(n,r)=(9,2),(7,1)$, through **six** variable trits, checking all 729 tails each, their two square roots with matched leading sign and the prefix bijections. The [code](fiftyeight/_horizons_rights.py) keeps the actual six-step correction at index 127 on both charts. As before, general lengths below are statements for independent streams.

Fix the **same installed bank of $2m+1$ slots** throughout, with $m$ arrivals per stream, alternating. Require a reply after every individual arrival. Disclose the requested stream after $a$ complete pairs. At a separate time after $b$ complete pairs disclose which of two disjoint groups of sizes $m,m+1$ contains the erased **report**. Each disclosure applies to later writes. Schedules are fixed conditional on hints. Only overwritten destinations are charged. Before the stream choice both alternatives must work. After the side signal there is still a possible erasure anywhere in its group.

The exact worst charge is
\[
 m+a+b+\min(a,b)
 +\begin{cases}
  \max(0,\lfloor(2(a-b)-m+2)/2\rfloor)& b\le a,\ 2a>m,\\
 0&\text{otherwise}.
 \end{cases}
\]
In particular two immediate hints cost $m$ writes. At $m=4$ the smaller active bank had cost six. Access to the full shared bank saves two. For $m=6$, $a=6$, receiving the loss bit at $b=0,1,2,3$ gives $16,17,18,19$. Waiting adds two writes per date but converts the later shortage by one.

The first line counts one write for every still relevant symbol and one more before the side hint. A single write could then be erased on the very next query. With $b\le a$ write $n=2b,p=2(a-b)$. At time $b$ let $w$ be the number of written entries in a possible erased group of size $g$, leaving $h=2m+1-g$ trusted entries in the other group. If $2a>h$, at time $a$ at least $2a-h+1$ group entries must have been written, by loss of one and capacity. A one-write arrival after the hint must be trusted, so $z$ excess writes can touch at most $2z$ group entries. If $2a>m+1$, sum the two necessary inequalities. Even allowing $v$ extra writes before the hint, the two initial occupancies sum to at most $2n+v$. The demands sum to $4a-2m+1$. Thus
\[
             v+4z\ge 2p-2m+1,
\]
giving the claimed integral excess. At $2a=m+1$ and $n>0$ the displayed excess is zero. At $2a=m+1,n=0$ the larger group alone needs two entries, proving the remaining lower bound.

For attainment when $a<b$, use one half per stream with systematic entries and a running checksum until $a$. Continue just the selected stream to $b$. If $b=m$ and the half is small, borrow one discarded slot for the last arrival. Otherwise after $b$ the selected half is either trusted, so its parity can be reclaimed, or guarded by its own checksum, leaving the trusted half available. Each later selected arrival then needs one write. With $a=b=m$ a single checksum on both streams suffices. Here are the remaining constructions for $b\le a$. The archive checks every individual prefix by ternary rank for both possible sides of the hint through $m=7$.

1. For $n>m$ put $k=2m+1-n$. Duplicate the first $k-1$ arrivals. Store the next one in the first half, and its sum with those duplicates in the second. Fill the remaining slots of both halves in order, updating the most recent common position in that half by adding each new value. The difference of the two updated positions is a signed sum of the initial duplicates and all subsequent private symbols, each with a nonzero coefficient. After learning the side, the uncertain half and the two groups of private values together with the trusted checksum recover everything under any allowed erasure. The $k-1$ trusted duplicates are free for all $p\le k-1$ arrivals. After selection keep the trusted checksum and trusted private values (at most $b$ slots when $b<m$) and at most $p/2$ new selected trusted entries. There are enough remaining trusted slots to finish.
2. When $0<n\le m$ duplicate the first $n-1$, then again put the next arrival in one half and its sum with the duplicates in the other. The $n$ uncertain entries and one trusted checksum $S$ suffice after the hint. $S$ is a linear combination of those $n$ entries with all nonzero coefficients. Work with $m$ trusted and $m+1$ uncertain, treating a surplus trusted slot as uncertain if necessary. The other $m-1$ trusted slots can take the next $p$ arrivals directly if they fit.
3. Otherwise let $u=p-(m-1)>0$ and $r=\lceil u/2\rceil$. Put $r-1$ fresh digits $A_i$ in trusted slots. Enter $r-1$ further digits in new pairs $B_i,B_i+A_i$ in the uncertain group. Use two writes on the next $B_r$. For even $u$ write $B_r$ and $B_r+S+\sum A_i$ in fresh uncertain slots. One relation on the uncertain block now has all nonzero coefficients. Release $S$ and every $A_i$. For odd $u$ write $B_r$ in a fresh slot and add $B_r+\sum A_i$ to one of the original uncertain entries, retaining $S$ as a trusted checksum. Substitution into the expression for $S$ gives a nonzero coefficient at every used uncertain entry. Release the $A_i$. Fill the trusted vacancies directly. On selection at most one trusted checksum and ordinary selected entries remain necessary. The checksum protects at least one early symbol from either stream, so there is room. At intermediate stages each $A_i$ was still trusted and either member of a pair sufficed.
4. For $n=0$, if $p\le m$ use only trusted slots. Otherwise take $p-m+1$ uncertain slots and use the [balanced-pair construction](campaign57_horizons.md#two-deformed-branches-with-both-order-and-erasure-hints) with $m$ trusted. It consumes $\lceil(p-m+1)/2\rceil$ extra writes. The final trusted entries are all systematic, so discarding unneeded ones suffices.

The construction permits actual overwrite of earlier reliable inputs. It does not require the writer to reconstruct data from physically missing memory. That stronger service is tested separately below.


## Beyond diagonal rescaling in the seven tags

The [previous formula](campaign57_horizons.md#repeated-full-labels-and-a-common-observation) first split a diagonalizable multiplicity matrix by its distinct eigenvalues, then used product sets grouped by proportional short readings. Here allow a different optimization. Preserve the seven Strassen tags as independent accounts, but within **one** tag allow arbitrary bilinear refactoring over the rationals. A permitted operation is recomputing a tag from its whole tensor instead of keeping a decomposition in a common eigenbasis. Work with the ordinary $2\times2$ short input $\begin{pmatrix}a&b\\c&d\end{pmatrix}$ and an arbitrary invertible multiplicity matrix $P$, $Q=P^{-1}$.

Start with the [seven Laurent formulas](fiftyseven/horizons_rank.py) in a commuting indeterminate $t$. All identities are coefficientwise Laurent identities, so replacing $t$ by $P$ and $t^{-1}$ by $Q$ is valid on the long indices. In the short-variable tags the following table gives the two slices after removing a common nonzero rank-one factor on the within-pair long coordinates. Signs of the short variables are displayed explicitly.

| Tag | Short variables | Two multiplicity slices |
|---|---|---|
|2|$c,d$|$I,P$|
|5|$a,b$|$Q,I$|
|6|$-a,c$|$P,I$|
|7|$b,-d$|$I,Q$|

For example $(t^{-1}c+d)t=c+td$. Retain the same set $K$ on the two long legs, size $k$. Write $\pi(B)$ for the tensor rank of the two-slice pencil $(I_k,B)$ over the chosen field. The other three tags have their earlier block rank, since elimination uses only $PQ=I$. The exact tag charge is
\[
 3\{k+\operatorname{rank}(I_k-P_{KK}Q_{KK})\}
       +2\pi(P_{KK})+2\pi(Q_{KK}).
\]
Removing or appending that fixed rank-one factor preserves tensor rank by restriction and extension. The rank $k$ of the identity is attainable for the pencil exactly if $B$ has an eigenbasis over the field. Indeed a decomposition with $k$ terms must express the identity through two bases with every first coefficient nonzero. Rescale these coefficients to one. The second matrix is diagonal between the resulting dual bases. Conversely those bases give the decomposition.

A single nontrivial Jordan block of any size $k\ge2$ costs $k+1$. It is cyclic, so in a power basis changing just the last column gives the companion of any split polynomial with distinct roots. This rank-one difference belongs only to the second slice. The inverse block is cyclic too, since its first nilpotent term has nonzero coefficient. Thus the full seven tags cost **$7k+4$**, with no diagonalizability assumption on this carrier. The same proof holds for a cyclic nonsplit operator over the rationals.

An interior choice of coordinates can now give a different single-deletion effect. Use
\[
 P=\begin{pmatrix}2&1\\-1&0\end{pmatrix},
 \qquad Q=\begin{pmatrix}0&-1\\1&2\end{pmatrix}.
\]
Full price is 18. Retaining either one coordinate costs **10**, as both scalar pencils cost one but the other three ranks are two. In the triangular Jordan chart the full price remains 18 and either restriction costs seven. The [checks](fiftyeight/_horizons_rank.py) include a quadratic irreducible over the rationals as a field control. These prices concern separately retained tags and give no lower bound for arbitrary tensor rank after sharing products between tags.


### What may be glued at a branch?

The [earlier Niven test](campaign57_nivenwalk.md#physical-receiver) used a shared character on a common primitive start. Permit an arbitrary stated relation between the reference start and the transported start, independent of the action. At fixed reference bits $(x,y)$, if two allowed transported starts have different $C$ values, opposite actions make **every** reading identical. Even a complete undamaged clock fails. Conversely, if the transported character descends to a known function $F(x,y)$ on the admissible reference states, the action is exactly $D+F(x,y)$. This requires no identification of the transported start itself.

Assume all four reference states occur. For an action decision under damage distance $h$, $d\ge h$ transported readings are forced by fixing the reference and changing the action. In addition for each displacement $\eta$ on which $F$ changes somewhere, the ordinary reference readings must separate $\eta$ at least $h$ times, since $D$ can then agree. These tests are also sufficient. Of the sixteen functions, the two constants require no reference readings. The six nonconstant affine choices activate two of the three reference inequalities. For instance $F=x$ requires $i+l,i+j\ge h$. The remaining **eight** functions activate all three and force exactly the same reference stock as identifying the point. Indeed invariance in even one nonzero direction would make the function descend to a one-bit quotient and hence be affine.

A concrete nonaffine attachment chooses transported start 5 if $xy=1$ and 1 otherwise. At odd multiplicity with one erased report, the original affine action price at tick nine was 16. The nonaffine action now costs **17** and attains it with one each of A,B,C and two D. The intervention changes the allowed attachment rule, retaining the same individual measurements. It shows how even an action-only client can force the entire point price by its choice of branch.


## Arrival information that comes too late

Freeze the next 128 disjoint 128-step windows from offset 57,344 of the calibrated fourteen-rule register. Keep [both horizons and two unavailable replacements](campaign57_horizons.md#primegame-advice-before-a-choice-of-horizon) at $h=64,128$ with $k=33,64$ respectively. The [certificate](fiftyeight/_horizons_dates.py) repeats the priority calculation, including the permanent null action. Every optimal-cost acceptable interval is shortened by the two denied dates except that a surviving null permits the rightmost common point. Two profiles conflict at $i$ precisely if those shortened intervals are disjoint for some applicable horizon. Pairwise intersection suffices by the interval property.

The sum of individual worst costs is **40,445** at the short horizon and **80,541** at the long horizon. Each separately requires two messages, jointly three. Giving the exact elapsed $P_{96}$ in advance reduces the latter to one. If it arrives on reaching its date, retain **every** earlier edge, removing a later one only when the two clock replies differ. The resulting graph still has the clique of windows **22,13,4** (zero based). Three colors suffice by the old policy. Even when the sender is given the first loss date, dates 32 and 63 still need two messages. The archive gives each price separately. Thus the minimum price for this clock as actually reached is unchanged.

The [earlier parity non-improvement](campaign57_horizons.md#primegame-advice-before-a-choice-of-horizon) fails to transfer. **79 of 128** advance elapsed parities cut the price to two, the first at $P_5$. Every other parity leaves it at three. Of all 127 known relative loss dates only 32 and 63 require more than one message.

One can also demand a first message optimal for the short client followed by optional refinement into jointly sufficient labels. The minimum number of leaves is still three. For every short edge require opposite binary labels and, for every union edge, forbid both labels zero. This two-literal formula is necessary for three leaves since one of the two branches must remain unsplit. It is sufficient because the long graph alone admits two colors. Implication closure gives a first partition, stored with the coloring and clique checks. The short bit can therefore remain the first decision boundary even where immediate joint transmission would have used a ternary alphabet.

On the [same nuisance chart](campaign57_horizons.md#primegame-advice-before-a-choice-of-horizon), there are two binary coordinates with duplicate individual addresses 7 and 52, 8 and 53. Adjusting the unused coordinate 0 keeps every other reading fixed while the two chosen bits vary. On a three-clique each bit needs both copies against loss of one address. **Four** paid addresses are sharp, versus zero for an exact advance clock and two for the short client alone. The alphabet and nuisance contract are essential here.


## Five links on the unmarked six-step turn

At the optimal acquisition plus travel bill **14**, retaining two-loss protection on the [unmarked 120-hypothesis board](campaign57_jointloss.md), the exact minimum number of links is **five**. A joint record of $k$ columns uses $k-1$ links. Contrary to my forecast a panel of **pairs and singletons** attains the minimum. The orientation-marked board still needs just one link before adding its installation fee.

At home take the following four independent experiments, retaining joint histograms within parentheses.
\[
                 4,\qquad(2,4),\qquad(2,4),\qquad(2,5).
\]
Exchange moving slots 2 and 3, numbering from zero. Take $4,(2,4),(2,4)$ there. Return home. This purchases twelve columns and exactly two crossings, the second the inverse of the first. In each of all 66 projections losing two named columns the actual multiset histograms separate all 120 assignments. The [calculation](fiftyeight/_horizons_turns.py) also verifies the [earlier marked schedule](campaign57_horizons.md#the-mark-changes-the-required-joint-observations) with all 28 pairs of erasures on both orientations. No products of unrelated marginals are supplied by the receiver.

For the lower bound associate dates 2,3,4 with their one-, two-, three-slot prefixes. Use a single constant symbol for date 5 because it gives terminal winding minus one on each tuple and hence has no membership cut. Its correlations still count. Enumerate closed walks on the five moving slots up to length eight, storing the current permutation and the union of accessible prefixes. Longer closed walks cost at least ten crossings, leaving fewer than the six necessary binary columns. Keep the cheapest walk length $n$ per menu, giving a relaxation if simultaneous access changes. Assign nonnegative multiplicities including the constant with sum $14-n$. Any two slot-membership words must differ in at least three places, or swapping those slots survives every remaining coordinate after erasing those differences. Apply each such constraint as soon as its last count is assigned. These tests alone leave **35, 170, 661, 5** multisets at lengths 2,4,6,8. The earlier thirty singleton clauses are deliberately omitted because three or more links can rescue two assignments with identical individual readings.

For each of 7,140 unordered pairs and each joint purchase $z$, let $d_z$ be the fewest columns to erase so the pair agrees after projection. Compute the sets $E_j(z)$ with $d_z\le j$ for $j=0,1,2$ by union over the loss of one possible column from the preceding equation. Record the ordinary singleton distance $b_z$ on those same columns. Every distinguishing marginal must be erased, so $d_z-b_z$ is nonnegative. It is at most $|z|-1$, by leaving one agreeing marginal if possible. For the entire multiset start with all the singleton distances and add the bonus $d_z-b_z$ for every chosen joint group, respecting stock. This accounts exactly for **independent** experimental records because agreement must hold in each one. Distances need only be known up to the threshold three. A bonus upper test at $j$ can count a pair with $b_z+j\ge3$ as passing, since such a test cannot decide survival of the entire multiset at two losses.

Keep three bitsets of pairs still compatible at zero, one and two losses. When adding an independent distance, union intersections of bitsets at budgets adding to the requested budget. If an unresolved pair still needs $v$ erasures in addition to its current distance to reach three, any solution must pay at least $v$ further links, and must choose at least one incident joint group with a positive bonus for that pair. Branch on every such group. Enumerate every nested prefix tuple at all 120 layouts even if the current walk might lack that layout. At termination a separate walk search enforces simultaneity and the actual histograms are replayed. A cheaper walk with the same menu could admit fewer joint groups, but the relaxed lower bound does not discard its costlier histories on that basis. At the five-link bound both the all-groups and pairs-only witnesses use two crossings. The only four-link exclusion needed is for the unrestricted groups.

### Destroying a slope-bank slot

The [120 normalized slope orders](campaign56_rewrites.md) have a fixed protected installation at minimum tap cost, and a second concrete installation optimized for four writes. Destroy one named slot in the initial frame before the sixth label arrives. One surviving basis remains readable. At each subsequent date still require a size-minimal bank protecting against a further reported erasure. Fix the installation. Compare reporting the slot before choosing the retained positions with reporting it after committing to them. A physically damaged slot can be written again.

Use the earlier two lift functionals $f,g$ on the sixth and seventh coefficients. For an eligible retained subset $H$ with $f=0$ and $|H|\le d-1$, put
\[
                  c(H)=d+1-|H|+\max(2,\#\{i\in H:g_i\ne0\}).
\]
This is the protected two-step minimum by [the completion argument](campaign56_rewrites.md#why-a-rewrite-can-be-forced). With known loss $j$ minimize over $H$ avoiding $j$. For an already settled schedule the bill is $c(H)+[j\in H]$ by actual repair. If a partial hint may choose one of several schedules while paying the original optimum, its minimum number of possible replies is the smallest family of optimal retained sets with empty intersection. A missing slot can then be assigned one avoiding set. The [enumeration](fiftyeight/_horizons_rights.py) checks every retained set and minimizes intersections by adjoining one set at a time.

| Installation | Original bill | Known-loss worst | Replies to retain bill | Committed worst | Orders |
|---|---:|---:|---:|---:|---:|
|Minimum taps|4|4|5|5|5|
|Minimum taps|4|5|Impossible|5|66|
|Minimum taps|5|5|3|6|1|
|Minimum taps|5|6|Impossible|6|42|
|Minimum taps|6|6|1|6|1|
|Minimum taps|6|7|Impossible|7|5|
|Four-write|4|4|5|5|5|
|Four-write|4|5|Impossible|5|115|

Of the minimum-tap frames, **six** distinguish the two reporting times in worst cost. Even a single binary hint fails to attain those six adaptive minima. Requiring minimal initial tap cost and then choosing an arbitrary new installation among *all* ties could change the counts. The table deliberately tests the same physical frames on both sides.


## Two moves against a tripled installation

Count a name when some clause hitting it has at most as many hits as withdrawals left. Keep all [1,188 potential masks](campaign56_retained.md) under each of the two orders, even for an incoming name. With three withdrawals, retire and replace one adversarially chosen name at each of the first two turns. In middle-first order the sharp simultaneous guarantees are **18, 3, 1**. Retiring the most recent arrival is legal. The upper bounds after issue allow arbitrary priorities and apply to both orders.

A minimum cover of the active names by revealed clauses has private representatives for its clauses. There are at most six by the old bound. Hence 18 active forces six disjoint triples, each of which is hit exactly by its covering clause. Every transversal has a private part $P_i$ for each of its six representatives. A mate hitting only part of $P_i$ splits it. In this definition each mate must leave something in every other private part by the common triple witnesses. Recall two [exact profile facts](campaign56_retained.md#why-twelve-forces-six-pairs). At most one part of a transversal can be split. For a split by $b$ any letter adding a clause beyond the transversal union and $b$ must hit every clause of $P_i$ missed by $b$.

**A restriction across all transversals.** Ignore every clause containing a whole triple. For any remaining clause meeting a triple choose a hit representative there and an avoiding one in each other group. Any avoiding mate in that triple now splits the private part. Consequently every triple touched by one of these remaining clauses has a member in the set of possible split mates, indices 558 through 562 and 576 through 579. Select one such member in each affected triple simultaneously. At most **two** parts of any transversal can be represented by these nine letters. To check this, for each of the 50 and 152 profiles with union $U$ intersect each of the nine letters contained in $U$ with $\bigcup_j P_j$. Count the distinct $i$ for which the result is $P_i$. The maximum is two in either order. The [calculation](fiftyeight/_horizons_rights.py) uses the complete old census. Simply substituting the one-split bound here would conflate the roles of the splitting mate and the chosen representative.

Call these at most two groups $A,B$, adjoining empty participants if necessary. Within the remaining clauses, the sets hit by an $A$ member and a $B$ member are comparable by inclusion. Otherwise two clauses witnessing incomparability give two splits on the same transversal, since no other group is touched. Choose a maximal set among these six sets. Call its member $a$ and its group $A$. Every remaining clause touching $B$ also hits $a$.

**First retirement.** Retire a different member of $A$. Its two survivors have their old shared clause. Every active $B$ member before replacement must have a witness with just itself and $a$. Indeed a clause originally containing a whole triple can now only reveal the two $A$ survivors. Two different such $B$ members would give a private seven by taking the other $A$ survivor, those two members and one of every other group. Thus at most three incumbents can be active. Suppose that a $B$ member is active via such a clause $D$. Any singleton must be $a$. A singleton at the other $A$ member gives another private seven, using $a$ with $D$, the singleton and a $B$ avoiding $D$.

To keep the $B$ member active an incoming letter must miss $D$. But for the incoming letter to be active it must hit a clause formerly empty or hit only by $a$. Choose the transversal with the other $A$ survivor and this $B$ member. The clause $D$ lies in its $B$ private part, missed by a $B$ mate. The incoming letter adds a clause outside that transversal and the mate. The split implication forces it to hit $D$. This applies to every such witness, proving the upper bound three even against a replacement chosen after the retirement.

**Second retirement.** Retire the incoming letter. Every old group still has at least two members. Two singleton incumbents in the same group give a private seven. In distinct groups they force two splits on a transversal containing both. If a singleton exists and the new replacement also has a singleton, it adds a clause beyond all incumbents. It must therefore hit every singleton of the incumbent, by applying the same split implication to each. This proves the upper bound one.


### Achieving both extrema

Use three copies each of the following letters in agenda, middle, seed order, with the six old raw priorities listed below them.
\[
     (7,2,1), (11,2,1), (19,2,1), (24,4,1), (24,2,9), (26,2,1)
           \quad\longleftrightarrow\quad 27,29,34,44,44,45 .
\]
Permit **at most one** adjacent swap of the retiring raw priority per replacement. On retirement in groups 1 through 6, suitable incoming raw priorities are $29,27,44,42,42,44$, with new middle and seed $(53,9)$ except that 42 uses $(2,9)$ at group 4 and $(8,1)$ at group 5. The original names have only two types of remaining incidence, a filled group or a broken pair. The incoming letter contributes outside the original union and leaves a private clause of the broken pair. Thus exactly three are active. For every first response the [ledger](../artifacts/campaign58/horizons.json) gives seven second responses, covering each of six original groups and the newcomer, with a direct incidence recount after each. At least one remains active, even against retirement of that newcomer. The prediction that adding 42 would be insufficient was false.

Freezing the raw inventory to its five distinct old values makes the **first** turn fail for either group issuing 44. On identical triples the outside contribution and surviving private clause are necessary. The [search](fiftyeight/_horizons_rights.py) checks this restriction directly. Giving every priority still has sharp worst guarantees 3 and 1. For the latter lower bound on success the computation may restrict attention to second arrivals adding outside the original union. No claim is made that this filter preserves the optimum for every individual second retirement.

For the nine-slot public order repeated twice, the sharp initial bill under the one-swap cap is **47**, with zero excess over the cheapest eligible prefixes. For a lower bound take a maximum-union transversal first. The [previous agenda restrictions](campaign57_horizons.md#a-necessary-test-at-all-twelve-choices) on its possible mates still apply separately to both other members. The [occupancy test](../test_composition58_horizons.py) uses capacity three on each of the six agenda sets in each row. Only the $7,11,19,24,24,\{25,26\}$ row can improve on 47. Without turnover restrictions its minimum is 43. There are no split indices for this family. Every transversal has the same union since replacing any one member cannot remove a clause, and one can also replace it back. Indeed the family cannot change on replacing one representative, since the agenda restrictions include **all** members. Every hit clause therefore contains a whole group. Three active names after a retirement require the newcomer to add a clause outside the union while missing some private clause of the broken representative. Every retiring name can occupy the corresponding representative position. The [prior one-swap filter](campaign57_horizons.md#the-two-sharp-installation-prices) then leaves exactly the displayed six raw choices. Minimize the prefix bill at each capacity vector with those choices and extend under a bound on the running excess. The successive minima are $3,5,8,11,13,16,17,18,20,24,27,30,34,36,40,42,43,47$, realized on a single schedule. Within this eligible family a truly frozen inventory at cap one cannot reach the first-turn optimum. On agenda 24 the necessary replacement test fails for every issued agenda, as it did for the old paired case.

## Beyond the tenth compass mean

Use the [pressure convention](campaign57_tenth.md) of averaging over compass direction for each complete periodic record, then average the resulting coefficients over the [distribution of complete records](campaign57_mixtures.md). On the left and right compare mixtures of balanced ten-step records. Both include the last step $-1$. There is an exact separation at **degree twelve** even when the entire joint law of the following measurements agrees.

* Every cyclic autocorrelation of the sign word.
* For **every** $k$, every cyclic autocorrelation of the sequence of products of $k$ consecutive signs.
* The interlaced clock pressure polynomial obtained by alternating $3+\sigma$ with the compulsory 3.

The [computation](fiftyeight/_horizons_ring.py) takes two reversal pairs at length ten, with canonicalization allowing rotation and global sign. Power agreement follows by reversing the products and translating the phase, as any extra sign is constant. Pressure agreement for this particular clock is directly checked on each pair. The powers only measure each product length against itself. Cross-correlations between distinct products are a different experiment.

Let $\Delta_j^A,\Delta_j^B$ be the paired differences in the mean log-pressure coefficients at trial dimension one. They are computed exactly by the [cyclic recursion](fiftyfive/_moments.py). Clear denominators in $(1,-\Delta_{10}^A/\Delta_{10}^B)$ and use the primitive integer pair of multiplicities $(a,b)$. Reverse sides if a multiplicity is negative. The true denominator of each probability is $|a|+|b|$. Draw the pair once, retaining its matched side throughout the spiral. By construction
\[
  a\Delta_{10}^A+b\Delta_{10}^B=0,\qquad
  a\Delta_{12}^A+b\Delta_{12}^B\ne0.
\]
Only the second inequality required a further computation after fitting the weights. The code pairs are 55 against 59 and 91 against 109 in the low-bit-first convention. Their tenth differences are approximately $-0.697022$ and $2.787358$, and their twelfth differences $-8.719111$ and $16.575081$. Both multiplicities are positive. After normalization the twelfth pressure difference is approximately **$-3.659216$**. Exact integers and rational values appear under the [compass entry](../artifacts/campaign58/horizons.json). This leaves costs of realizing mixtures distinct from those of a single record.

To transfer this first difference to **dimension**, apply the [tenth-order conversion](campaign57_tenth.md#the-conversion-cost). Every pair agrees through order nine. Within each one the square of the consecutive triple sum is preserved, so their two tenth differences are exactly the pressure differences divided by $G=10\log2$. They cancel in the mixtures. All odd means vanish by changing compass by $\pi$. At order twelve the dimension differences are polynomials in $G^{-1}$ with rational coefficients and no constant term. In fact the implicit equation after subtracting the base pressure has form
\[
    d-1=G^{-1}\sum_{j\ge1}P_j(d,\theta)\rho^j.
\]
The transfer at each fixed order uses rational arithmetic at $d=1$, including for trial derivatives. The exponent binomials are polynomial in $d$, harmonic descent uses powers of two, and positive radial orders are summed by the geometric recurrence. The same convergence argument as at ten applies with finite cutoff twelve. Every term involving an earlier coefficient of $d-1$ contributes another factor of $G^{-1}$. Hence the linear coefficient of the averaged difference is exactly the nonzero weighted twelfth pressure difference above divided by the total mass. By transcendence of $\log 2$ (a nonzero algebraic logarithm of 2 would contradict Lindemann's theorem), this polynomial cannot vanish. This proof asserts no sign or numerical size for the dimension difference.


## Retaining two bits at different times

In the [rank-flag problem](campaign57_horizons.md) fix the 3,012 weighted tuples of seven grades. Keep one joint question on at most two passed sites. Now permit a later binary question on any single passed site, including a site used earlier. Charge the same fee at each use. The best deterministic no-flag cost summed over all maps is 71,823,655,907. Stop on failure or on a logically forced verdict. The [calculation](fiftyeight/_horizons_rank.py) tests the previous threshold $q=10289/187489$ in exact integral units, one ordinary probe costing 187,489 and a paid flag 10,289.

For a **lower bound on cost**, grant all ranks of the selected sites for the price of their bit. The question then becomes a short decision recursion. Before either purchase the history is just a set $S$ of passes in some order. Compute the cheapest cost of reaching that set by choosing its last pass and adding the number of maps reaching the preceding set, charging one ordinary probe on each. Thereafter retain the ordered tuple of sites already disclosed, the rank values there and the set of passes. The mass in a cell comes from summing over supersets of the pass set with the specified ranks. In a nonterminal cell an ordinary probe costs its fee times that mass plus the value of its all-pass child. A paid disclosure costs its fee times the mass plus the sum of child values. A cell of zero or full successful mass has zero future cost. Minimize over all remaining legal choices. The first purchase is grouped into orbits by the verified invertible binary substitutions, preserving both the passed set and the queried subset as marked data. No symmetry is imposed on the two answers or on later choices.


All **21** first-purchase orbits give nonnegative excess at $q$, including under this generous relaxation. The only zeros have $S=(1,2,3,4,5)$ and queried sites $(2,3)$ or $(2,4)$ up to symmetry. As an independent comparison at five passes, any further ordinary probe determines the verdict. For each of the 16 first cells, the possible branches are accept, reject, probe, or a single-site binary test followed by one of the first three decisions per answer. Enumerate the seven bipartitions of the four ranks per site. For each pair of branches place each first cell on its cheaper legal branch. This covers every joint bit, with constant decisions allowed. At $(1,2)$ the excess in scaled units rises from 614,212,144 under full disclosure to 860,949,488. At the two tight pairs the binary excess is still zero, with the original “either rank zero” rule.

Thus the exact last useful fee remains **$10289/187489$**. The forecast of a higher threshold failed. Every larger positive fee is no better by monotonicity and the original witness strictly improves the bill at every smaller fee. The comparison leaves open different first and second tariffs or a series of further joint predicates.

## A parity obstruction on a one-edge path

In the [binary edited multiplication contract](campaign57_horizons.md#both-ends-against-one-exterior) at $(D,g)=(4,1)$, **the one-edge representative 1 is impossible** for any number of ordinary exterior blocks and genuine independent exterior deletions. It survived all individual linear prices. Retaining the integer multiplicities simultaneously makes the difference.

For one local edge on two blocks, write $p$ for the number of exterior deletions. Substitution of $k=1+p$ in the two budget equations gives $p+1$ intact exterior blocks, and $4p+10$ products after eliminating the two independent leaves of each deletion. The short label is one of 1 through 15. Use the same oriented probes as in [LVI](campaign56_hubprice.md#exterior-accounting). For probe $j$ write the price of label $s$ as $u_{js}$, an intact price $b_j$, a centre price $f_{ji}$ for type $i$, and local price $c_j$. In terms of the lifted matrix $G$ on the path and the observations $P,Q$, the price is the minimum completion rank
\[
             \operatorname{rk}(PG)+\operatorname{rk}(GQ)-\operatorname{rk}(PGQ).
\]
Its direct-sum additivity here concerns the observations. No direct-sum assertion about tensor rank is needed.

At this edge the [archived weight rows](../artifacts/campaign57/horizons.json) 35 and 69, indexed from zero, both give equality. The respective common product prices, intact prices and centre prices are $(40,136,24)$ and $(232,792,136)$. The local prices are 264 and 1,528. These use the whole budget in either case. Consequently every probe of positive weight in at least one of these rows also has equality, since all its slacks are nonnegative. For common label counts $z_s$ and centre counts $p_i$ this forces
\[
 \sum_s u_{js} z_s-\sum_i (b_j+f_{ji})p_i=c_j+b_j.
\]
Only three probes are needed for a contradiction. They use the scalar map D of [LIII](campaign53_tradeoff.md) in orientation zero and the same four-dimensional map in [LIV](campaign54_slack.md) twice with different square flips. The centre columns below are the prices $f$, before adding the intact price.

| Probe | Local | Intact | Centres | Labels 1 through 15 |
|---|---:|---:|---|---|
|6|4|2|0,1,1,0|0,1,1,1,1,0,0,0,0,1,1,1,1,0,0|
|12|15|8|1,1,0,1|3,2,3,3,2,1,2,3,2,3,1,2,2,2,2|
|21|16|8|1,0,1,1|3,3,2,2,3,1,2,3,2,2,2,3,1,2,2|

Every product column sums to an even integer. So do the intact and centre columns. The local sum is **35**. The [test](../test_composition58_horizons.py) reads the old charges independently of the new integer linear system and recomputes these three local ranks. The same parity obstruction applies to any union for which these three probes are all tight and the combined local sum odd.

For comparison the [full system](fiftyeight/_horizons_rank.py) stacks every probe belonging to any tight weight, along with $\sum_s z_s-4\sum_i p_i=10$. The integer test asks if adjoining the right side changes the column Hermite normal form. All three representatives pass rational consistency. Their ranks are 12, 14 and 7 respectively for 0,1,3. Only 1 fails the integer test. It even passes a separate constraint on directions of long vectors. Indeed in a rank-minimal completion whose rank equals the sum of the individual ranks, the column spaces of the summands lie in the total column space, and the same holds for row spaces. Their images under $P$ and $Q^t$ must therefore lie in the images of $PG$ and $(GQ)^t$. This restriction also holds on projecting to the local block of the observed direct sum.

For each eligible short label test both local four-bit long masks separately against the left and right kernels of these observed matrices, applying the corresponding flip and transposition to all three tensor legs. Keep every combination of nonzero projections passing the tests and take the span of their binary outer products. A zero projection on one side contributes nothing locally. For 0,1,3 respectively this leaves **1,517, 1,967, 3,375** candidates of span ranks **57,57,64**. The target lies in each span even after omitting any one short label. Passing these tests supplies neither nonnegative counts nor an actual common product decomposition. Cases 0 and 3, longer components and arbitrary additional components remain open.


## What are the new deep connections between the recurring lines that the past campaigns revealed?

1. **A parity check becomes decisive only after equality fixes the supports.** On the edited tensor, equality forces a local total of 35 from columns all of even total. In the eight-label primitive problem, the original projection calculation did not require a singular coordinate basis. Looking for a lost binary direction first exposed one, despite 500 failed orders. The common step is to form the image lattice *after fixing the legal observations*. Next apply the tensor's three-probe comparison to orientations on longer chains with one common exterior. In reverse start from binary directions of the catalogue receivers in [the pivot study](campaign58_calibrations.md#the-cost-of-the-missing-pivot) and optimize the true inverse among their avoiding orders. If a probe has positive slack its charge cannot be treated as an equality.
2. **Some distinctions are cheap only before a commitment.** The Primegame clock reduces the joint alphabet from three to one in advance. On arrival it cannot help the earlier clique. Yet a short-client optimum with two messages extends to the three joint leaves without a premium. This gives a control for the [successive decision problem](campaign58_plan.md#lead-question). Here the three leaves have lengths 1,2,2 and the maximum transmission is two bits. The two-instruction complementarity in the ternary store instead changes the actual number of writes. Test whether a small advance partition of the loss sites attains each slope installation's best later repair. In reverse grant one earlier announced clock bit on the same register and require the shorter client's *physical* two addresses to remain on every path of a four-address installation.
3. **Product measurements and joint experiments are sensitive to different order.** Every autocorrelation of a consecutive product can survive compass reversal. The mixture still changes at twelve. On an unmarked winding board five links between actual pairs suffice, whereas the marginal ambiguity calculation alone would lose the effect. Compare relative phases between distinct product lengths on the four matching compass words before taking any angular mean. In reverse choose the sparse winding joins via candidate phase statistics, then insist on the complete histogram and all losses on the same route. A prospective failure would isolate the missing address rather than call the moment sufficient.
4. **Angular unfolding supplies information which ordering a spectrum cannot restore.** Extra phase samples cannot decide which of two plausible origins supplied a coefficient vector even on the full-frequency list. Conversely several actual prime-label fields have nonzero projection onto the hidden-centre kernel even after local centring. Repeat both readings on a common spiral with one physically retained half-side and priced loss of a cut. In reverse use the annular deletion witnesses to nominate a smallest set of addressed sites, then verify both the frequency inverse and the held-band residual after deleting each such site. A reduction in residual would not establish a universal law of the primes.
5. **Choosing the common group after a disclosure is a real operation.** A marked rotation of the [two loop axes](campaign58_movement.md#the-joined-octonionic-differential) can change the joint spectrum with no change in either individual spectrum. The finite clock has the same experimental requirement of measuring the actual attachment. A nonlinear attachment can raise the action bill to the full point price. Test two distinct attachments under a shared clock error and a simultaneous change of octonion frame. Return the resulting invariant or failure to the two-stream service with one hidden alignment. The loop exponents and finite alphabet costs are separate quantities.

## Register

| ID | Actual outcome | Evidence |
|---|---|---|
| `operation-links` | Bounded lexicographic bad regions give an exact uniform storage test with a reset. Quotas one and two remove finite observation on both full menus. | [Criterion and controls](campaign58_horizons.md#a-finite-criterion-for-toll-stability) |
| `rigidity` | Middle-first activity 18,3,1 is simultaneously sharp. One-swap issue costs 47. Additional priority 42 suffices through both turns. | [Transversal proof](campaign58_horizons.md#two-moves-against-a-tripled-installation) and [schedule](campaign58_horizons.md#achieving-both-extrema) |
| `collatz-rival` | Two blocks first improve at depth three. Gaps can be infinite. In 33 of 96 physical policies a two-place reserve lowers the peak at the third repair deadline. | [Witness and orders](campaign58_horizons.md#minimum-depth-for-a-second-temporary-block) |
| `metasearch` | Three tight probes exclude path 1 at four by parity. A later individual flag does not raise 10289/187489. A single Jordan block costs 7k+4 for separate tags. | [Parity](campaign58_horizons.md#a-parity-obstruction-on-a-one-edge-path), [threshold](campaign58_horizons.md#retaining-two-bits-at-different-times) and [tags](campaign58_horizons.md#beyond-diagonal-rescaling-in-the-seven-tags) |
| `primegame` | Reached clock needs three messages and four addresses. Advance clock needs one message. Short advice extends without extra leaves. Parity helps at 79 advance dates. | [Arrival comparison](campaign58_horizons.md#arrival-information-that-comes-too-late) |
| `hodge` | The two-label split doubles both denominators. A first nonintegral coordinate receiver at eight labels admits 223 integral one-row repairs. | [Projection and positive populations](campaign58_horizons.md#splitting-a-primitive-class-into-two-new-labels) and [inverse prices](campaign58_horizons.md#a-first-nonintegral-coordinate-receiver) |
| `singular-descent` | Two independent announcement dates have an exact write law. Six tap installations separate early loss reporting from commitment. Two losses on the fixed 665 lift still attain q+7. | [Writes](campaign58_horizons.md#unequal-dates-for-the-two-branch-hints), [physical loss](campaign58_horizons.md#destroying-a-slope-bank-slot), [supply](campaign58_horizons.md#two-specific-requests-on-the-same-population), [loops](campaign58_movement.md#the-joined-octonionic-differential) |
| `geometric-compression` | Actual prime fields see hidden-centre cycles at 7875 and 8775. A hidden-origin frequency response costs 19 after one loss. Matched product powers admit a twelfth separation in mixtures. | [Fields](campaign58_horizons.md#detecting-the-ambiguity-on-actual-labels), [frequencies](campaign58_horizons.md#keeping-the-origin-hidden), [mixtures](campaign58_horizons.md#beyond-the-tenth-compass-mean) and [uniform bound](campaign58_horizons.md#nonuniform-growth-at-the-interlaced-clock) |
| `first-returns` | Exactly five links at unmarked price fourteen. Pairs suffice. Unknown damage shifts the first Niven decision and nonlinear attachment can force the point bill. | [Routes](campaign58_horizons.md#five-links-on-the-unmarked-six-step-turn), [clock](campaign58_horizons.md#an-unknown-repair-budget-on-the-niven-clock) and [attachment](campaign58_horizons.md#what-may-be-glued-at-a-branch) |

## Next scope

| ID | Candidate discovery | Prospective control |
|---|---|---|
| `operation-links` | Find the finite observer criterion without a hub reset, allowing different reachable eventual faces and changing quotas. | Preserve the mixed and series prices. Separate two disconnected pumping components from components linked in one direction. |
| `rigidity` | Determine the first maximum through three replacements under a four-withdrawal allowance. Price unrestricted turnover and seed first separately. | Reuse the two-group bound on partial clauses. Force retirement of a fresh arrival and compare a precommitted exclusion of that move. |
| `collatz-rival` | Determine the largest finite gap at unit and triple quotas with feasible intermediate service. Bound the depth needed to realize each value. | Compare the three-swap construction and the old growing family. Keep assignment decisions fixed through a reserve deadline before permitting reoptimization. |
| `metasearch` | Resolve 0 and 3 with common nonnegative counts, coupled vector spaces and longer path parity. Find the two-fee frontier and prices on repeated cyclic blocks. | Omit one parity probe, compare whole-rank disclosure with actual bits and test the triangular and conjugated Jordan charts. |
| `primegame` | Can an early parity instruction lead to the best adaptive transmission and installed cost on a fresh register with delayed losses? | Freeze offset 73728 and both freezes. Price actual 7 and 52 before 8 and 53 and test the old three-clique under P5 and P96. |
| `hodge` | Optimize one-loss recovery over eight-label coordinate panels with unrestricted first choice. Classify other index obstructions, extend the four-row Catalan and common CM searches. | Test the index-two witness and the full support split. Charge coefficient sums, positive masses, placements and all deleted rows on one realization. |
| `singular-descent` | Couple a damaged address to the two independent announcements and to an unknown chart. Lower the inventory if the 665 generator can change after losses. | Compare the fixed 853 and 928 stocks, the six hint-sensitive banks, actual overlaps, both heat exponents and unchanged trace. |
| `geometric-compression` | Test a single record at twelve, mixed product lengths, unbounded offsets and directed losses of spiral sites. Carry paid drift, menus and preview tradeoffs. | Hold complete bands around 9675 and 10575 with both origins. Use means, trend, a cut, the successor wave, and exact admissible randomizations before identifying a gain. |
| `first-returns` | Locate the first winding board where pairs lose to triples at a fixed walk budget. Transfer the branch attachment price to multiple clients with unknown starting lifts. | Preserve all projected laws after two damaged columns. Compare the marked optimum against one protected phase and the complete Niven clock. |


## Research omissions and constraints

### Policy restrictions

None of the nine scoped questions required a policy omission here. The integer observations concern public spiral labels, incidence, recovery and dynamics.

### Interrupted investigations

The two replay panels had no planned mathematical branch interrupted. A first independent unit test for the nonlinear Niven comparison used the transported action in place of its observed bit while also applying the attachment in the decision. It incorrectly gave cost eight on the affine control. The corrected test uses state $(x,y,D)$ and decision $D+F(x,y)$ and checks both attachments. The failed greedy search for an index obstruction at eight labels is retained in the data. A later structured witness and its 223 repairs are checked separately in the [test file](../test_composition58_horizons.py).

### Mathematical obstacles

* For `operation-links` the pumping proof needs a genuine neutral return. Variable reachable faces and quotas depending on history are outside its conclusion. For `rigidity`, the sharp 47 is for the stated cap and repeated public slots. The 43 lower issue bill alone does not solve best unrestricted turnover. The upper activity argument applies to the seed-first rule, for which simultaneous attainment still needs study.
* For `collatz-rival`, infeasible starts make the unqualified largest gap infinite at the indicated depths. The sharp finite-path maximum is still unknown. Assignment costs in the calendar compare the stated commitment policies. The final forward-looking control can use the completed assignment. No orbit statement follows from the finite visits.
* For `metasearch` the parity argument uses two equalities at one edge. Arbitrary extra components could destroy those equalities. Surviving 0 and 3 have consistent **signed** counts under these tests. The Jordan formula preserves seven accounts and the flag limit uses equal tariffs. For `primegame` parity varies between actual tape segments. The clique concerns the specified replacement windows and advance sender, with a different alphabet possible if other tape information is supplied.
* For `hodge` the discriminant test handles any stated support, while the all-size price comparison requires the two-label transfer. The single damaged coordinate calculation fixes an initial panel. The separate [Catalan](campaign58_calibrations.md#the-cost-of-the-missing-pivot) and [common integral installation](campaign58_geometry.md#3-five-integral-outputs-one-unavailable-place) questions require their own physical menus. Their unrestricted redesign and shared-lift questions beyond the realized cases remain open.
* For `singular-descent` the all-length formula concerns erased reports. Physical destruction was tested on the fixed 120 paired choices of installed frames. The 665 extension uses a fixed signed lift and optional later choice of demand. Changing that lift after loss, reoptimizing over every initial tap tie, coupling the announcement dates to actual loop alignment and testing further gain lattices remain distinct problems.
* For `geometric-compression` the four-arm proof requires the stated matched windows, power observations and bounded offsets. It leaves unrestricted growth families open. The twelfth comparison uses a distribution of complete words. It neither finds a single matched pair at twelve nor estimates the sign of the dimension coefficient. A folded phase is weaker than a phase recorded jointly with a physical half. For `first-returns` the sharp five only concerns this turn length and budget. The gluing test states the allowed relation explicitly. It does not derive arbitrary angular lifts from incomplete observations.

### Technical limitations

The four replay computations use one thermally paced core. The two additional seven-radius bands are short by design. They cover every radius and both origins on those intervals. Wider independent bands, different wave panels and a quiet wall-clock comparison are still wanted. Angular gains and transfer roots are numerical. The conditional permutation formulas are exact for the declared group of cell reversals, evaluated numerically. They do not sample all permutations or supply a significance model. The pressure-coefficient and integral exclusions use exact arithmetic. The first calendar replay's elapsed total uses the wrapper receipt, including formatting and tracing. Individual task entries are CPU times. No host speed comparison is intended.

### Scope deviations

The calendar uses a separately due trit with the previous assignments fixed when deferred. A reserve that could change owner or choose a new assignment later would be another optimization problem. The interlaced test gained a uniform estimate on the four-arm family and a degree-twelve result in mixtures. The wider original instrument, pending and single-byte contracts belong to the [preview comparison](campaign58_preview.md). The measured-loop analysis is in the [movement chapter](campaign58_movement.md#the-joined-octonionic-differential). The address and two-axis gluing checks are in [geometry](campaign58_geometry.md#4-a-correct-address-before-a-common-lift). Their conclusions do not follow from the finite branch model here.

The announcements, price laws and search scopes in this chapter retain their [forecasts](fiftyeight/horizons.md). In particular failures of the scaled improvements, protection by priority 42, parity transfer, extra rank fee, slope 36 and exclusion of pair-only links have different outcomes and evidence. The revised tests preserve the unsuccessful controls. The reported upper activity bound uses the whole transversal family to resolve the two potentially affected groups. Choosing only one maximum-union transversal was insufficient for that step.
