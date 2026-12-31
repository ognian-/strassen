# What must be ready before a second request?

[Geometry of Context](context/README.md) · [Plan](campaign59_plan.md) · [Core forecast](fiftynine/renewals.md) · [Renewals](fiftynine/renewals.py) · [Receipts](../artifacts/campaign59/renewals.json) · [Tests](../test_composition59_renewals.py)

An independent choice of reset dates changes the usefulness of a code even when its limiting rate is favorable. In the actual digit controller the converse occurs. Keeping the full seven-bit state cheaply by wiring lets the receiver choose from a **smaller** table after every edit. Below, distinguish the cost of retaining observations from the cost of committing to a first action and from the cost of reproducing a witness.

## A paid flush on the two unequal streams

Keep the [chronological stream](campaign58_calibrations.md), both individual unequal priors and the first winning persistence exponents $e=7,8$. The sender flushes full packets of $D$ polarities and one remaining partial packet if necessary. Use the same code parameters for all packets. Reinstall the entire header, including the last partial packet, with the original public maximum length field. Charge one initial polarity and two dictionary bits. Each fixed Rice parameter $k$ costs $k+1$ unary header bits. No record can assume its predecessor's final state, even in a long constant run. Each *present* polarity run of length $l$ costs $k+1+\lfloor(l-1)/2^k\rfloor$ bits. An absent polarity uses no run token. The predictive variant uses a separate installed $k$ for each current polarity. This requires no new transition token since run polarities alternate.

| Prior | $n$ | Control | First winning $D$ | Packets | $k$ | Ceiling of expected flag cost | First $D$ if both parameters are charged |
|---|---:|---:|---:|---:|---:|---:|---:|
| Unequal I | 732688 | 22698103 | **1521** | 482 | 7 | 44663 | **1837** |
| Unequal II | 376832 | 11631046 | **6730** | 56 | 8 | 9740 | **8375** |

Both winners use the second geometry and record 1 (zero-based), with base costs 22,653,424 and 11,621,299. Both two-parameter winners choose equal parameters at the first successful deadline. On the other viable count pair of the second stream, different parameters $(8,9)$ first succeed at 10,185 after paying both headers, compared with 8,565 for one. The independent $e=0$ control admits no win even with arbitrary packet lengths for these stationary codes.

To verify minimality write $p=x/n$ for the stationary probability of a polarity and $q=(1-p)2^{-e}$ for leaving it. A packet of length $L$ expects $p+(L-1)pq$ runs of this polarity. Each multiple $i$ of $2^k$ in $[1,L-1]$ contributes
\[
 \bigl(p+(L-1-i)pq\bigr)(1-q)^i
\]
expected quotient bits by survival from an initial or later run start. The implementation uses directed fixed-point geometric sums with denominator $10^{30}$ and the [previous doubling routine](fiftyeight/calibrations_stream.py). The tests independently sum the multiples for each winning receipt.

The header-free rate of this leg is $pq(k+1+y/(1-y))$ where $y=(1-q)^{2^k}$. A packet's expected run code length is at least its length times this rate. Concatenating consecutive stationary segments cannot increase total cost, since a boundary merger adds at most one quotient bit and saves a whole token. Let the number of segments tend to infinity. A downward rate bound therefore limits the maximum possible packet count even with minimal headers and excludes noncompetitive parameters. Larger $k$ than the original length width cannot improve anything. Scan every remaining $D$ in increasing order for each of the five distinct count pairs and both protocols, keeping the cheapest base cost at fixed counts. Every surviving branch reaches its first win before the 60,000 cap. This is a fixed periodic policy. Variable stopping, an announced gap or a changing predictor would define another code. In reverse, a dated delivery requiring a reset at least once per 1,520 arrivals cannot use the first periodic win. The price of a round-trip descriptor should be charged on every reset.

## A reusable controller without a transition table

Keep the [two physical receipt populations and 38 commands](campaign56_editchain.md). The state $y=x\mathbin{\mathrm{div}}4$ contains seven bits. The two dropped low bits never affect those seven after any public edit. In particular removing a bit pulls higher bits down and appends the specified bit. All 512 possible inputs to each edit pass the wire identity. Induction therefore gives the exact state at every legal future request. This uses the already sharp seven-bit storage width. Only the choice of coordinate is read out through a separate projection.

At each physical receipt let the legal coordinate mask be its ambiguity XOR restricted to $\{2,5\}$ on A or $\{1,5\}$ on B. A unique message needs no distinction. Project $y$ to the parities indexed by the following row masks, least significant address bit first. Table bit one asks for coordinate 5 and zero for the other. The full tape need only answer forced requests.

| Schedule | Rows | Tape as integer | Checked legal edits into ambiguous states | Rank |
|---|---|---:|---:|---:|
| A | 6, 65, 27 | 69 | 1560 | 3 |
| B | 3, 12, 17, 33, 68 | 1353245326 | 1944 | 5 |

**Optimal rank among linear readouts.** Forbid every XOR between two opposite forced sets. A kernel is feasible precisely when it contains none of those differences. Complementation preserves the forced sets. Adjoining the all-ones vector to a feasible kernel therefore stays feasible. Enumerate extensions by a vector with every translate allowed, deduplicating equal subspaces. The successive populations starting in dimension one are $1,24,32,4$ and $1,3$. This part of the proof concerns terminal lookup. Using the three or five parity bits alone as reusable states would contradict the original lower bound.

**Two cost readings.** If the seven input positions are public, the seven live bits, seven-bit parity masks and direct tables cost 36 and 74 bits. For the [literal installation tariff](campaign56_editchain.md#literal-installation), pay also nine bits for input mask 508. Each parity row has even weight so its last bit follows from the first six. With schedule-specified rank the resulting installations are **42 and 78** versus 48 and 80 at seven reads. Both use a single table access, one transmitted bit and public routing. If every XOR is charged separately, the displayed row evaluations cost five XORs per decision. Charging these only on the new implementation at $1/32$ bit each consumes the setup savings after $38.4$ and $12.8$ decisions. If instead both implementations pay for every XOR, even the old complement-folded tables must form their relative bits, five and six with the direct reference-bit implementation. This comparison licenses neither free machine instructions nor five-bit reusable B storage.

Against the older eight-read A and nine-read B setups of 33 and 50, with free wiring and the same table tariff, the seven-read setups tie at 288 and 448 reliable records. The old transient policy doubles all seven reads, breaks a disagreement with a third read and bills comparisons, giving one third of these crossing counts in the continuous price convention. The one-coordinate persistent obstruction in LVI survives. The different [135/40 primary at persistent depth eight](campaign58_observations.md#clean-expected-depth-under-a-persistent-cap) is retained unchanged. These are different validation contracts.

## The exact entrance followed by two blocks

Use the [LVIII $5V-1$ start, letter update, heights and powers](campaign58_movement.md#how-to-lift-a-prescribed-entrance). The two failed 17- and 18-letter attempts still give zero consistent progressions. The length-22 word gives 42. A start in one is impossible with the stated entrance and prefix guard. The first limiting height would be six and the actual correction is nonnegative, already above 5.45.

There is also a complete **compatibility rule** for the *arithmetic* question if the height restriction is changed. After $m$ letters put $A=P_m+2^m$. Then $2^m(R_m+1)=A3^k+M_m$. Work on a progression for which the prefix and its companion are fixed and the final level varies by $2^u$ with $u\ge1$ and $u+2\ge m$. For $A\ne0$, let $a=v_2(A)$. To realize a prescribed offset modulo $2^b$ it is necessary and sufficient that the existing offset agree through
\[
 \min(b,a+u+2-m)
\]
low bits. Indeed $v_2(3^{2^u}-1)=u+2$ by repeated squaring. Each successive doubling then chooses exactly one next bit, keeping all lower bits. For $A=0$ the offset is constant. A further fixed final level residue is handled by first refining the progression. A final height in an open interval containing $P_m/2^m$ follows by increasing the lift. Exact endpoints require the sign of the correction, and for a prescribed interval away from the limit only finitely many levels could enter it. Since $M_m\ge0$, at each candidate drop the allowable $k$ form an interval found by solving two monotone comparisons with $M_m3^{-k}$. Intersect that interval with the surviving progressions and the prefix tests. This gives a finite decision algorithm even when a practical enumeration is too large.

For the known entrance, after one of its first winning offers of length $l=16$ or $17$ the total length is $m=22+l$. The level varies by $2^{37}$ and $A$ is odd. Exactly $f=39-m$ bits remain fixed. Given a second word of length $n\le17$ every companion after these $f$ letters is attainable. Its next letter is the low offset XOR the next reference letter. Changing the first still-free low bit of the offset changes that next companion bit after the already fixed prefix, since those divisions by two remove one low bit each and the multipliers are odd. Thus the number of possible companions with $t$ ones is exactly $\binom{n-f}{t-c}$ where $c$ is the forced count. The [archive](../artifacts/campaign59/renewals.json) lists the second offers of the fixed height library at the limiting entry, the full count vector, and one actual initial exponent for each nonnegative admissible drop up to six. It verifies all prefix bounds using the explicit height correction. Specifying parities on one positive reference start fixes a residue by odd multipliers and gives a genuine positive companion for sufficiently large starts. The claims concern chosen legal continuations. They impose no first-successful-policy condition.


| First length | Second reference offers at the limiting entry | (Reference, drop) witnesses through six | Companion multiplicity, summed over these offers and drops | References allowing a second drop six |
|---|---:|---:|---:|---:|
| 16 | 103 | 535 | 1,844,375 | 17 |
| 17 | 105 | 478 | 2,895,674 | 6 |

Each row takes one entrance progression as a starting point. The low forced bits agree on all 42 initial progressions. A second drop of six can follow the first six, for example with second word $0111111110111$ and initial exponent 271,734,178,945,912 in the first row, or $101011111110111$ and 1,629,905,917,156,216 in the second. Multiplicities count different companion *strings* separately at each offer. The entry and height library are the ones in [the fixed-rate search](campaign57_movement.md). For each second offer use only the permitted maximum drop from that rate, clipped at six. Equality on an interval endpoint is outside this count.

For efficient reconstruction, let $K_0$ be the initial exponent on the chosen progression, $k$ its exponent just before the second reference, and $s,t$ the numbers of ones in the second reference and companion. Write $P',M'$ for the updated two numerators. The actual level shift is $2^{37}j$ **also in the final exponent**. Since $m+n\le56<78$,
\[
 3^{2^{37}j}\equiv 1+2^{39}\eta j\pmod{2^{m+n}},
 \qquad \eta=(3^{2^{37}}-1)/2^{39}\quad\text{odd}.
\]
Solve $P'3^{k-s+t}(1+2^{39}\eta j)\equiv-M'\pmod{2^{m+n}}$, then replay at $K_0+2^{37}j$. The numerator condition forces the companion uniquely by successive reduction and division. In the implementation all powers are taken at finite precision. The slow construction chooses the free bits successively. These two forms of lift are independently checkable. Even with a fixed return, the next offset recovers arbitrary companion bits as the modulus is refined.

## Closing the last two directed harmonic prices

[Additional forecast](fiftynine/shortedits.md) · [Packed test](fiftynine/shortedits.py) · [Small certificate](../artifacts/campaign59/shortedits.json) · [Independent replay](../test_composition59_shortedits.py)

**Theorem.** For B message 7 at phases zero and seven, the first unrestricted directed price improving support 24 is **992** in both cases. The preceding [interval](campaign58_observations.md#directed-harmonic-edits) was 968–1128. At phase zero toggle the high bit exactly above
\[
  U=\{12,13,29,45,60\}.
\]
For phase seven use the reflection $x\mapsto63-x$ of that list. Each map has directed work 992, cyclic work 270, support 16. The induced five-set has three internal edges. Searching only connected sets had missed it. Reflection takes the 64-term sign at phase zero to that at phase seven. Taking complements also preserves both conclusions.

**Work to Hamming distance.** Use the [same conventions as LVII](campaign57_observations.md#hidden-phases-and-directed-edits). Write $w_i$ for excess directed work of output coordinate $i$ divided by four. It is integral by balance and cut parity, and at least five for a noncoordinate by the [slice bound](campaign54_harmonics.md#proof-of-the-edit-threshold). Thus $F<992$ gives $\sum w_i\le23$ and at most four exceptions. With a single exceptional coordinate only the missing axis can change. To correct the nonzero XOR of the negative addresses this must be the top axis, with an odd number of toggles. Identify the smaller toggle set up to complement. Its six-cube boundary is at most 23, allowing only cardinalities one, three and five.

With at least two exceptions each $w_i\le18$. Influence is $1+w_i/32$. The mass on degree one is therefore at least $1-18/32$ by Parseval and balance. One correlation in magnitude is at least $1/4$. Thus each output is within $2l_i$ changes of a signed input coordinate, $l_i\le24$. The pair of slices $L_i,R_i$ of changes both have size $l_i$. Let $a_i=|L_i\cap R_i|$. As in LVII,
\[
 2w_i=\partial L_i+\partial R_i-2l_i+2a_i.
\]
Use the cube bound $b(l)=6l-2\sum_{j<l}\operatorname{popcount}(j)$ for each boundary. Indeed the internal edge bound $E(l)=\sum_{j<l}\operatorname{popcount}(j)$ follows by splitting a coordinate and using $E(r+s)\ge E(r)+E(s)+\min(r,s)$, checked for all sums through 64. Consequently $b(l)-l$ first takes values $5,8,11,12$, and is at least 15 for $5\le l\le24$. Two exceptions cannot have $l_i\ge5$. Since $24+4<32$, any two nearby signed axes are distinct by orthogonality of permutation outputs. Align them by a signed permutation. This preserves $F$ and support. We do not make that identification when reporting cyclic work.

A useful further inequality comes from the actual bijection. On each of the $2(l_i-a_i)$ raw pairs with exactly one move along axis $i$, the two images have the same $i$-bit. At least one of the inputs must change another coordinate, otherwise the images coincide. Hence
\[
 a_i\ge l_i-\sum_{j\ne i}l_j,\qquad
 w_i\ge b(l_i)-l_i+\max(0,2l_i-\sum_j l_j).
\]
Testing the integer sizes through four axes gives $\sum_i l_i\le6$. This calculation depends only on the scalar cut bounds. Thus at most twelve sign memberships can have changed. Equality requires every displaced input to travel one edge, changing sign. The six displaced negative inputs would toggle the checkerboard parity of their address XOR an even number of times. The initial negative-address XOR is the top unit because the lower word has an odd number of negatives. A strict reduction requires zero XOR as below. Twelve is impossible and the number of changes is even. This leaves **at most ten**.

**A divisibility filter.** Let $f$ be the resulting balanced sign on seven bits. In this paragraph Walsh coefficients are unnormalized. For any nonzero mask $v$,
\[
 \widehat f(v)=-128+4\sum_{x\in N}[v\cdot x=1]
\]
where $N$ is its negative set. Modulo eight this also holds at zero. A nonzero XOR of $N$ forces at least 64 nonzero coefficients by linearity. For zero XOR, $\widehat f/8\bmod2$ has Boolean degree at most two. Expand the binary parity of $v_ix_i$ as a sum of singletons minus twice the pair products modulo four. The singleton sums are even. A nonzero multilinear Boolean polynomial of degree at most two on seven inputs has weight at least 32, by taking a top-degree monomial and fixing all other bits. A strict drop below 24 therefore requires **every coefficient divisible by sixteen**.

Split into top slices and form the half-sum $G=(f_0+f_1)/2$ and half-difference $D=(f_0-f_1)/2$ on the six-cube. Their spectra occupy opposite halves and are separately divisible by eight. The support $C$ of $G$ is exactly the positions with one changed sign. It is even and of size at most ten. A nonzero $G$ requires at least eight entries to produce any nonzero coefficient.

* Size ten is impossible. The indicator of $C$ has even sums against every monomial of degree at most two. For this, take the unsigned reduction modulo two of the signed singleton and pair moments of $G$. They are divisible by four and two respectively, by differences of the Walsh coefficients. In particular every affine hyperplane cuts $C$ evenly. Moreover each nonempty slice has at least four points. Its size and first moments vanish modulo two by the same calculation with the affine indicator inserted. Two distinct points cannot have zero XOR. Thus the indicator's Walsh coefficients have magnitudes 2 or 10. Parseval gives precisely four of magnitude 10, so the affine span has dimension four. Restricted to that span, orthogonality still holds against every degree-at-most-two polynomial. On four bits the orthogonal space has dimension $16-(1+4+6)=5$ and consists exactly of affine functions. Their weights exclude ten.
* At size eight the same slice argument gives magnitudes zero or eight. Parseval forces eight coefficients of magnitude eight, hence the points form an affine three-flat. This uses the fact that the characters constant on a set are the annihilator of its difference span.

**Finite completion.** Write $h$ for the original lower sign. For $C=\varnothing$, $D=h$ with one, three or five toggles by the XOR condition. Divisibility by eight requires the new negative XOR on six bits to vanish. The toggled positions therefore XOR to the old value 13. Singles and triples give minimum 24, including the unrestricted singleton check. For five, enumerate the first four positions and force the fifth. The 119,133 increasing lists give unrestricted minimum support 13. Among those strictly below 24 the least boundary is 24. For multiple exceptional axes, a five-list could conceivably cost less via a different lift. That possibility needs a separate argument below.

For $|C|=8$, $D=h$ off the flat with at most one further sign reversal and zero on the flat. The XOR of its negative positions outside the flat must be zero. Indeed each coordinate occupies a multiple of four of the 56 remaining positions, and the difference between the constant and that coordinate's Walsh value is a multiple of eight. Thus the XOR of the remaining negative positions before correction either permits no reversal or prescribes its only possible address. The 11,160 flats give 242 and 9,845 candidate checks respectively. Minimum support of $D$ is 22 and 16. Since $G$ has eight nonzero entries and every coefficient is divisible by eight, its spectrum has exactly eight terms. Neither case gives a strict drop.

**Could another lift realize five vertical reversals at lower work?** Ten changes require $\sum l_i\ge5$. The corrected vertical positions $U$ have odd cardinality. A top-axis change is essential, and the output top bit differs from the aligned input on $2l_{\rm top}$ points. Within each top slice use $h$ to charge a sign change whenever the lower position moves. This alone need not charge all ten to the top axis. The remaining small configurations are treated below.


Write $S_i$ for the input set moving along coordinate $i$ and $\partial_i$ for edges in direction $i$ leaving a set. Then
\[
  w_i=\frac12\partial S_i-\partial_i S_i .
\]
When $\sum l_i=5$, all ten displacements are axial and sign-changing. The sets $S_i$ partition the altered set $K=U\times\{0,1\}$. Every edge charged by $\partial_i S_i$ goes from a point moving along it to another moved point. Otherwise a stationary image would collide with the moving point. Thus these are distinct edges between the parts. Consequently $w\ge\partial K/2=\partial U\ge24$.

When $\sum l_i=6$, the cut and overlap bounds with $w\le23$ leave only $(l_i,l_j)=(2,4)$ or $(3,3)$. One of these axes must be the top axis by the negative XOR. The other five bits partition the board into squares where the two free bits $x,t$ are permuted. Up to an irrelevant sign the source character on each is $t+\alpha x$ over the binary field. For $s$ corrected vertical positions the target character adds the indicator of a subset of $s$ values of $x$.

Here is the small enumeration used to close these cases. For every permutation of four points and both slopes, retain a square only if the resulting change mask is equal on the two top slices. Record $s$, the two lower-slice change counts $l_i,l_j$, the overlaps $a_i,a_j$, and whether either count was two on this square. Add up to six nontrivial records, stopping if $\sum s>5$ or $\sum l>6$. Test equality at both bounds and keep $b(l_i)-l_i+b(l_j)-l_j+a_i+a_j\le23$. The [standalone test](../test_composition59_shortedits.py) checks the following consequences, after sorting by $l$.

* At $(2,4)$ the overlaps sum to three. If the larger overlap is three on the four-slice, two optimal four-point sets would share exactly three points. They must be squares to have all four internal edges. Distinct affine squares cannot meet in three points. Otherwise the four-slice overlap is two, the two-slice overlap one, and that smaller coordinate changed once per slice on each of two squares. For its two slices to give optimal edges, those edges would have to join these same two projected vertices of the fixed five bits. The extra free bit must be constant along each edge. Thus their overlap is zero or two.
* At $(3,3)$ the overlaps sum to one. Each coordinate changes once per slice on three squares. For the coordinate with overlap one, both three-point sets must be connected to attain the two necessary internal edges. Since each slice projects injectively onto the same three fixed-bit labels, every internal edge preserves the extra free bit. Again overlap can be only zero or the whole set.

These contradictions close the alternative-lift gap. The cyclic price is checked on the actual witnesses, with no minimization of cyclic work among directed winners claimed.

### The exchange derivative constraints

For a common strict drop on the eight exchange histories in all 42 phases use the [LVIII derivative obstruction](campaign58_observations.md#directed-harmonic-edits). Set $D(x)=g(x,0)\oplus g(x,1)$ for the address map. All 42 residue sums by XOR must equal some common $e\ne0$. Let $r$ be its Hamming weight. Twenty lower addresses occur singly, contributing $20r$ to the sum of vertical lengths. The 22 other residue classes each occur twice. The sum in each pair is at least $r$, and at least three for $r=1$ since both displacement vectors are nonzero.

Color every lower address by the parity of $|D(x)|$. A lower edge of unlike colors has at least three horizontal crossings summed over its two copies, instead of the usual two. For odd $r$ there are precisely 22 minority points. For even $r$ let $j$ count duplicated classes of odd displacements. Each even pair costs at least $\max(4,r)$, and there are $2j$ odd vertices. Therefore the following quantities lower-bound the excess *undirected* price above 448:
\[
\begin{aligned}
 &20r+22\max(3,r)+b(22)-64 && (r\text{ odd}),\\
 &20r+jr+(22-j)\max(4,r)+b(2j)-64 && (r\text{ even}).
\end{aligned}
\]
The minimum is 60, giving **$F\ge1016$**.

[The constructed map](../artifacts/campaign59/renewals.json) has $e=64$ and meets the absolute negative-XOR equation as well on all 336 words. It has *exactly* 64 degree-six output parities, the minimum required by the derivative test. Each of the 11 pairs $(2j,2j+1)$ and its copy 42 later fills one four-point square in each half of the output. The singleton columns occupy the remaining forty places. One orientation is adjusted if necessary. Direct charges are $(1992,252)$. Several words improve, but even a 41-to-52 increase occurs. Thus jointly attaining the high-degree count and derivative conditions does not suffice for strict improvement. The general simultaneous question remains open.


## A stronger reset lower bound

The four winning deadlines above also resist **irregular predetermined** packet lengths for the same fixed code parameters. Here is the return from a run code to a general calendar. Let $d=2^k$, $y=(1-q)^d$ and $R=pq(k+1+y/(1-y))$ for each leg. With
\[
 A=p(1-q)\left(k+1+\frac{y}{1-y}\right)
   -\frac{d\,pq\,y}{(1-y)^2},
\]
the infinite sum of quotient terms plus token charges is $RL+A$. This extends the affine summands of the finite expression, allowing negative terms beyond the packet end. The omitted tail at $L-1=Md+u$, $0\le u<d$, is
\[
 \frac{p y^{M+1}}{1-y}\left(1+uq-\frac{dq}{1-y}\right).
\]
Since $1-y\le dq$ and $d(M+1)\ge L$, this is at most $p(1-q)^L$. The tail tends to zero and subadditivity gives $A\ge0$. For $m$ lengths adding to $n$ and bounded above by $D$, the chord bound on $(1-q)^L$ gives the total lower bound
\[
 nR+mA-p\left[m-\frac nD (1-(1-q)^D)\right].
\]
Sum both legs and add $m$ full headers. The coefficient of $m$ is positive, so take $m=\lceil n/D\rceil$. The [test](../test_composition59_renewals.py) checks $D$ one below each periodic winner, every admitted count pair and every parameter using directed rounding on 112 fractional bits. Choosing lengths in response to the observed polarities would lose the stationary packet law. The proof does not cover that model.

The [ten-bit rotation descriptor](campaign59_rotpair.md) supplies a held tariff. Its one-time charge fits the first stream's winning margin and exceeds the second. Requiring it after every reset defeats both first deadlines. At twice each deadline that repeated tariff fits again. This separates reusing an address from reusing a predictor.

## Temporal repair and a reservation date

The [LVII separated construction](campaign57_horizons.md#quotas-eligibility-and-temporal-repair) realizes a provisional gap $q-1$ with either one or two temporary blocks. A more economical depth is
\[
 d=2q+b,\qquad b=\min\{j:3^j-1-j\ge q\}.
\]
Indeed use every possible group prefix modulo $3^b$ except 0 and the $b$ low destinations $3^i$, taking any $q$ of them. Low left zeros cannot land in any destination with their own prefix. They saturate every low quota both early and finally, so the additional groups must stay internal on both dates. In each group retain the old depth-two arrangement $X=(8,8\mid7,7,2,2)$, $Y=(7,5\mid0,0,2,2)$ above its prefix. Final upper demand forces the two 8s onto the two 2 destinations. Thus two group-early slots cannot be consecutive in any relative permutation cycle. Length at least three costs at least $3/2$ swaps per such slot. A cheaper two-cycle needs an initially blocked late slot. If $B+2$ slots were initially blocked then the first swap must clear two late slots, giving another legal free initial late assignment. This leaves the same lower count as $B+1$. The old pairwise construction between distinct groups uses up to $2\lfloor(B+1)/2\rfloor$ blocked slots, then cross-pairs the remaining slots in different groups to repair each pair in three swaps. Every intermediate lower quota survives. Thus the endpoint costs $2q$ and the paid journey costs
\[
 3q-\min(q,\lfloor(B+1)/2\rfloor).
\]
The register verifies $q=2,3,4,6,9,20$, $B=0,1,2$ and the old depth-three savings at two temporary blocks. This saves one level whenever $3^{b-1}<q\le3^b-1-b$. Minimality here is within the stated disjoint-prefix design.

For an arbitrary fixed depth $d$ a shortest finite path has no repeated assignment. In fact identify assignments differing only by permutations of equal **right** residues modulo $3^d$. For any given path one can lift each successive move in the quotient by choosing any labelled tokens of the prescribed residues at the two positions. A repeated quotient state can thus be excised. With multiplicities $m_r$ this bounds the length by $(3d)!/\prod m_r!-1$. The exact extremal finite gap across all depth-$d$ inputs remains open. Any rule requiring a blocked intermediate when no temporary blocks are allowed can still incur infinite cost.

The [physical visits](campaign58_horizons.md) give a separate reservation problem. The identity order 1234 with the two recorded choices zero has optimal peak three even when the last-minute unit repair lands at any of the four dates, provided the first carry alone must be chosen before that date is disclosed. Fixing **two** carries first raises the peak to four. For each of the archived orders and choices form the aggregate demand $w_i$ and constrain the outgoing carry $y_i$ by $0\le y_i\le\min(2,w_i)$, with zero outside the three interior cuts. Minimize
\[
 \max_i\{w_i+y_{i-1}-y_i+[i=j]\}
\]
over completions at known surcharge date $j$, maximize over $j$, then minimize over the fixed first carries. The archive stores every winner and the four resulting peaks. This reservation concerns a separate physical order, with no free relabelling of its visits.


Of the 96 order and option combinations, only $1234/0/0$ and $1234/0/1$ pay more after two reservations. In both, fixing the first two carries at zero gives the worst bills $(3,4,3,3)$ in surcharge order. A third reservation of one gives $(3,4,4,3)$, still peak four.

### A linear upper bound and an exact test for a finite price

[Second forecast](fiftynine/quotalift.md) · [Construction](fiftynine/quotalift.py) · [Labelled paths](../artifacts/campaign59/quotalift.json) · [Replay](../test_composition59_quotalift.py)

A stronger result supplants the factorial estimate **whenever $B\ge1$**. Assume a legal early assignment, one edge per layer, and a legal target assignment, three per layer. Late filling is free. Every move after launch must leave at least one at every layer and at most $B$ blocked pairs. Use the provisional convention from [LVI](campaign56_latedebt.md). For each residue $r$ modulo $3^d$ let $a_r,b_r$ count the **late** left and right occurrences. Put
\[
 H=\max\{0,\max_r(a_r+b_r-2d)\}.
\]

**Theorem.** A provisional journey is finite exactly when $H\le B+1$. If an unblocked initial filling is required, the criterion is $H=0$ under the same positive allowance thereafter. A journey costs at most $4d$ swaps. When its price is finite the excess over the unrestricted endpoint distance is at most **$3d$**.

First $H$ is the minimum possible number of late blocks. The lower bound counts incident endpoints. For an elementary construction, take any blocked late pair $(r,r)$. If some late pair avoids $r$ swap their right entries and clear at least one block. Otherwise every pair touches $r$, and the surplus count is exact. A swap can remove at most two blocks. If a valid first move must remove two, both positions are late, hence its result was already an allowed late filling. This proves necessity.

If $H=B+1$, take a minimal late filling. Every late pair touches a common residue $r$. Let $m$ early pairs avoid $r$, naming $m$ different layers. Swapping one of these pairs with a late block works if its layer also occurs late or if either new edge supplies it. Suppose none works. Then no late endpoint paired with $r$ can supply any of these $m$ layers. Nor can an endpoint of an early pair already touching $r$, since those have different layer names. In the target, at most $2m$ incident pairs can supply the $m$ layers, using the remaining early endpoints. Globally the number of endpoints of color $r$ is $2d+H+d-m$. The target has no blocked edge, so exactly $m-H$ target pairs avoid $r$. But $2m+(m-H)<3m$. This contradiction proves that one initial swap can pay for the surplus block.

Now start from **any** valid state. Protect one current edge per layer. Fix a legal target with distinct right tokens. Whenever possible choose an already matched target edge as protector. Mark a layer settled when its protector is a target edge. With $m$ unsettled layers, there are $3m$ target edges of these names. Settled protectors cannot touch them. At most $2m$ of these target edges touch endpoints of unsettled protectors. Thus at least $m$ are available with **both endpoints free**. A transposition places any one of them, producing at most one new blocked pair. Give it protection and release the old protector of that layer.

At capacity, take a free blocked pair $(r,r)$. If a free pair avoids $r$, exchange these two right tokens to clear at least one block before choosing the target edge. This costs one extra swap and preserves every protector. Otherwise the $2d$ free positions contain at least $2d+1$ endpoints of color $r$. Among the $2d+m$ target pairs left after discarding settled protectors, fewer than $m$ can avoid that color. One of our available target edges must touch $r$. Its placement cannot increase the number of blocks. Indeed if the displaced pair becomes blocked then its color is $r$, and the old pair at the moving $r$ endpoint was already blocked. This proves progress at every stage.

After at most $2d$ swaps there is one protected target edge at each layer. Sorting the remaining $2d$ right tokens takes at most $2d-1$ further swaps. When a block exists place the correct destination at that position first. A block can move but no new net block arises. With none present any target placement is allowed because capacity is positive. Together with a possible launch this gives $4d$.

For the bound on **excess**, take an unrestricted nearest endpoint pair, with distance $D$. One always has $D\le d$ since for a fixed target one can correct each wrong early position by one swap and choose the initial late order so the final late assignment agrees. This choice is possible by labelling the free initial late slots backwards through those swaps. Let $b$ be the number of initial blocks. Then $b\le D$ by counting incident blocked positions cycle by cycle only when each cycle has at least one unblocked position. Such a choice can always be made. A nontrivial relative cycle entirely in the late part could be made correct immediately at no cost and would contradict minimality. Each remaining cycle of length $l$ meets an early position and thus has at most $l-1$ blocks.

Clean to $H$ for free with at most $b-H$ late swaps. Let $e=[H=B+1]$ indicate the paid launch. Each intervening transposition increases remaining distance by at most one. Every actual target placement reduces it by one, and each preparatory clearing swap adds at most one in addition to the swap itself. There are at most $d$ such clearings. Thus the excess is at most
\[
 (b-H)+2e+2d\ \le\ 3d
\]
since $B\ge1$. This argument also applies if there are several legal early assignments on the fixed early populations. Their residual $H$ is the same.

**A relative bound.** The same argument in fact gives excess at most **$3D$**, independently of the depth. Initially at most $2D$ positions differ from the selected target, by the cycle formula. Each cleaning swap and the possible launch touches a blocked position already differing from that target. It can therefore increase the discrepancy count by at most one. After launch there are at most $2D+b-H+e\le3D$ discrepancies. Choose maximal already matched protection. Each still unsettled layer has **all three** target positions discrepant, so at most $D$ such layers remain. Only those can incur a preparatory clearing swap. Substitute $D$ for $d$ in the excess estimate.

**Incidence alone.** No comparison of sizes of ternary valuations was used in the upper bound. Give any two finite lists colors, forbid equal colors, and label a permissible directed pair by any function of its ordered colors. Let the early quota at label $j$ be $a_j$ and the final one $b_j\ge3a_j$, with $A=\sum a_j$ and $N=\sum b_j$. Keep all the old floors and permit a positive number of blocks. Replace $2d$ in the definition of $H$ by $N-A$. The same criterion holds, the absolute construction takes at most $N+A$ swaps, and the relative bound remains $3D$ excess.

For the launch proof take all label names having at least one early pair avoiding $r$. Write $a$ for their combined early quota and $m$ for the number of these nonincident pairs. If no exchange with a block is possible, these labels have no late supply. In a target at most $a-m+2m$ incident pairs can supply them, counting one endpoint per old incident pair at those labels and two per nonincident pair. Together with $m-H$ nonincident target pairs this is less than $3a$. For later progress, with $s>0$ unsettled protectors at label $j$, the number of remaining target pairs of that name is at least $b_j-(a_j-s)\ge3s$. This is precisely the count used in both the protective choice and the relative bound. Finally sorting the $N-A$ free positions costs at most $N-A-1$ after at most $2A$ swaps and one possible launch. The result holds when the target quotas are given *exactly*, and a legal target is assumed available. Three is the best uniform sufficient ratio as proved below.

### Why the factor three is sharp

The smallest uniform sufficient ratio in that theorem is **three**, even if labels are the original ternary layers. For each integer $a\ge1$ use early quota $a$ and final quota $3a-1$ on every layer. Put $n=2a+2$ and $d=n+1$. The early lists are given by $a$ copies of
\[
  (0,1),\qquad (3^{i-1},4\cdot3^{i-1})\quad(1\le i\le n).
\]
Each pair gives layer $i$ starting at zero. These pair types are forced in every early optimum. Only the highest type can meet the highest quota, so consume it and descend.

Construct the **final target** first.

* Use $3a-1$ copies of $(0,1)$.
* For every $2\le i\le n$ use $a$ copies each of $(3^{i-1},0)$ and $(0,4\cdot3^{i-1})$. These supply $2a$ pairs at each layer 1 through $n-1$.
* For each $1\le i\le n$ add $a-1$ copies of $(1,1+3^i)$. At layer $n$ add $a$ copies each of $(1,1+3^n)$ and $(4+3^n,4)$.

Subtract the early left and right **multisets** from this target to obtain the late arrivals. All counts are nonnegative. Every nonzero late entry has valuation zero. There are $(n+1)(2a-1)$ late positions and the two late zero counts are $a(n-1)+2a-1$ and $a(n-1)$. Their excess is exactly two, so $H=2$. As before lift repeated residues to distinct positive representatives.

Take $B=1$. A launch from three initial blocks would have to clear two late blocks, contradicting minimality of $H$. Thus it must start from two, forcing every late pair to touch zero. Every unblocked late edge then supplies layer zero. To lower the block count by one the first swap must exchange a late $(0,0)$ with an early nonincident pair at some layer $i\ge1$. But both replacements have layer $i-1$. The floor at $i$ immediately fails. The valid target and the necessary launch count coexist with an **infinite** journey price. The ratios $3-1/a$ approach three. The [independent check](../test_composition59_quotalift.py) exhausts all early and late destination orders and every first swap at $a=1,d=5$.

There is also a short incidence version using four labels $A,B,C,Z$. Use three distinct colors named $A,B,C$. A pair of them has the label of the opposite vertex of the triangle. Paired with a common color $r$, each has its own label. The early sides each have $a$ copies of each triangle color. Add $a$ copies of $z$ on the left and $r$ on the right, with $zr$ the only early $Z$ pair. Every legal early matching must use those $Z$ pairs. A triangle edge cannot be replaced by two edges to $r$ while preserving its label.

In the final target retain $a$ copies of $zr$, and pair every early triangle endpoint with a new $r$. Add $a-1$ private pairs of fresh colors per triangle label, one private $Z$ pair and $2a-2$ pairs from $r$ to the right color of that $Z$ pair. Each fresh color with $r$ gets label $Z$. Unused pairs may be assigned arbitrarily respecting the early $Z$ rule. The late side size is $8a-4$, and late $r$ counts $5a-2,3a$ again give $H=2$. Minimum fillings touch $r$ everywhere late and cannot launch. These symmetric labels explain the counting obstruction without digit order. For the specific colors $0,1,2,3$ the opposite-vertex rule fails for first differing digits. The decreasing chain above is what transfers the obstruction back to the original geometry.

The ternary failure extends to any prescribed positive $B$ by replacing $n$ with $2a+B+1$. The same counts give $H=n-2a=B+1$. Nothing else in the construction changes. Thus the loss of one final edge per label matters even when the allowed temporary damage was fixed first.

### Removing the extra initial levels

The earlier common-prefix construction can itself be shortened to **$d=2q$**, for $q\ge2$. Set $c_j=\sum_{i<j}9^i$ and use the same six-pair group at $a\mapsto c_j+9^ja$, starting at $j=0$. Every later group has base-nine digit 1 at position $j$, absent from both earlier lists. Cross-pairs involving $j$ and any later group therefore reach at most level $2j+1$. Inside group $j$ any equality of the two indicated digits gives a block, since the higher digits are all zero. Distinct actual starts come from distinct positive lifts by multiples of $3^d$ as before.

Descend from the highest two layers. Only the last group can supply their full demand, using all of its slots. Remove it and repeat. This works at the early and final dates, forcing the same internal matching used in the original cycle lower bound. If $d=2q+1$ append one early and two late copies of $(c_q,c_q+9^q)$ as the final layer, removing them first in the induction. In the existing three-swap construction the two left 7s always meet 0s, preserving the lower layer of each group, and an 8 giving up an upper edge gains another at that same step. Cross-pairs can add incidental lower-layer supply without violating a floor. Thus the exact old gap survives without any extra initial levels.

Consequently for any fixed positive $B$ the largest finite provisional gap at depth $d$ is **of order $d$**. For $d\ge4$ it lies between
\[
 \max(0,\lfloor d/2\rfloor-\lfloor(B+1)/2\rfloor)
 \quad\text{and}\quad 3d .
\]
In particular every positive integer gap $g$ can be attained with either one or two temporary blocks by depth $2g+2$ and needs depth at least $\lceil g/3\rceil$. The exact extremal coefficient and a similarly general upper bound with **zero** temporary blocks are open. At zero the blocked-slot argument cannot begin from a completely unblocked assignment.

**Independent stress cases.** The archive follows every valid labelled state of two depth-two instances to a specified target at $B=1,2$. On the first instance 288 and 558 states meet the initial floors and allowance. The algorithm takes at most five and six swaps. On the second there are 352 and 448 such states, with maxima seven and seven. These are constructive lengths. They need not be shortest distances. The dominant-color controls through depth ten force both a paid initial clearance and the saturated case with no usable auxiliary pair. The separated construction replays both parities of depth for $q=2,3,4,8$ under caps zero through two.

## A common prefix on the actual odd ray

[Extended forecast](fiftynine/ringshift.md) · [Lifts, menus and tests](fiftynine/ringshift.py) · [Archive](../artifacts/campaign59/ringshift.json) · [Independent replay](../test_composition59_ringshift.py)

Previously each seam could already act on the history. Here fix the *same* four old letters under $|x|<1$, $x=2r-\sqrt{n+1}$, $h=r\bmod4$, and only then disclose a two-letter continuation law. The five interventions are retention, forbidding odd after odd, tolerance $5/4$, and seam shifts $\pm1/4$. The new successor rule acts also across the disclosure boundary. The original all-ones arithmetic guard remains one.

A sample follows two odd shortcuts $n\mapsto(3n+1)/2$. For the exact old and new right sets intersect open intervals after each step
\[
 x'\ =3x/2+d,\qquad d\equiv 2h'-3h\pmod4.
\]
Use denominators $4\cdot2^i$ and every possible integer $d$ between $-4$ and $4$. The bounds follow from the two clipped endpoints. This establishes necessity. For sufficiency choose the midpoint of a surviving final interval and propagate backward. Give $r_5$ its terminal residue. The equations $3r_i=2r_{i+1}-d_i$ determine $r_0$ modulo $2^7$ by backward inversion. Add $2^{56}$ to that residue. Round $(2r_0-x_0)^2$ to the nearest multiple $A$ of $4^5$.

For **each accepted** word the program then checks all six strict bands by integer squares on both starts $A-1$ and $A+4^5-1$, verifies all ten odd shortcuts and checks the reported residues on the same integer radii. The observed secant ratio is exactly $9^5/4^5$ for every accepted case. Both starts are inside the same odd cylinder. This realizes the branch derivative exactly. In particular that measured derivative alone cannot decide the continuation rights. Interior points are sufficient here and we preserve the [LVII public-date distinction](campaign57_rights.md) by working with the moving coordinate only. Other intervening public phases are unconstrained in this test.

The 228 surviving prefixes admit 2,476, 1,600, 2,992, 2,380 and 2,380 two-letter continuations respectively. The exact state count at the boundary is the number of distinct tuples of continuation masks. Necessity follows by asking a distinguishing legal question. Storing that tuple's rank suffices.

| Continuations still possible at the boundary | Classes | Bits |
|---|---:|---:|
| Any one law known in advance | 12 to 14 | 4 |
| Old or successor ban | 21 | 5 |
| Previous two or wider | 33 | 6 |
| Either signed shift | 40 | 6 |
| Either shift or wider | 40 | 6 |
| Either shift or successor ban | 63 | 6 |
| Either shift, old or successor ban | **69** | **7** |
| All five | **69** | **7** |

Four laws are necessary to exhibit the seventh bit. The only four-law subfamily reaching it omits widening. The two signed shifts already determine the wider reading on this population, even though taking the bitwise union of those masks is wrong on **80 of 228** prefixes. For example, on $0013$ both shifts give mask 24495 and widening gives 65535. A permissible two-date trajectory can cross from one side to the other. The extra information lies in the *relation* between the two whole masks.

Here is a physical separator. Prefixes $0000$ and $0022$ have identical original, successor-ban and wider masks $(65535,24415,65535)$. Under the positive shift the continuation $10$ is legal only for the former. Start at
\[
 20769187434139365776069412922885119
\]
or that integer plus 1,024 and use initial radius 72,057,594,037,928,032. The succeeding five radii are in the archive. Thus the same branch slope on an actual cylinder coexists with a different continuation right. No infinite positive orbit assertion is needed.

## A third physical ring and the north request

Use all 125 seam triples $c_5,c_6,c_7\in\{0,\ldots,4\}$ on radii 5,6,7. In each ring the five slopes are $(-3,-1,0,1,3)$. Site $i$ has node $1+4r^2+r(a_i+8[i<c_r])$ and value $x^2y=r^3[i=2]$. Request subsets arrive via fair independent bits. The decision asks whether those values admit an integer polynomial modulo $5^p$. Keep the **old** north at absolute index 6, the second site on radius six.

**North becomes essential exactly when $c_6\ge2$ and $c_7\le2$.** Its node 139 or 187 has residue 4 or 2. The only possible nonzero site with either residue is site 2 on radius seven, of node 197 when $c_7\le2$. Then the two values differ already modulo five. These two requests alone prove necessity on $5\cdot3\cdot3=45$ triples. Otherwise the entire residue class of the north request has zero value. It is independent of every other class at all prime-power precisions. Indeed residue indicators have integral representatives $1-(x-a)^{4\cdot5^{p-1}}$ modulo $5^p$, so local solutions combine pointwise. This proves sufficiency at every positive $p$ and gives an exact first seam where the two-ring erasure fails.

For the whole receiver enumerate the minimal infeasible masks within single residues. At each step of the Newton test take a remaining node whose product of differences from previous nodes has least truncated valuation. The residual must be divisible by the corresponding power of five. Each chosen coefficient is unique modulo $5^p$ divided by that power. Altering the representative cannot affect the remaining evaluations because their products have at least the same valuation. This proves the feasibility test. Reconstruct the earlier two-ring obstruction masks at precision four and compare with the stored masks before extending. The two-ring prices themselves come from LVIII.

For each family $F$ of minimal masks, a zero reply deletes masks containing the bit. A one reply removes the bit and drops nonminimal masks. Write $c(F)$ for the optimal mean number of reads. Minimize $1+(c(F_0)+c(F_1))/2$ over active sites and charge zero at a constant decision. The exact integer unit is $1/32768$. We retain *all* minimizing roots. To find the smallest first message menu, cover every root set by a named first site. A second calculation forces one common first site, then reveals the cuts in full. An additional intervention hides whether **one** announced cut moved by one step. The cost of the same first action is averaged over the two resulting cases. The program stores each full pair of root sets for an extremizer.


| Precision $p$ | Different tests | Optimal mean with all seams | Mean with seams hidden for the first read | Worst excess for one undivulged move |
|---|---:|---:|---:|---:|
| 1 through 3 | 16 | 2.62375 | 2.68375 | $1/16$ |
| 4 | 85 | 3.838041015625 | 3.898041015625 | $1/16$ |

The concealed column fixes the first site before learning any seam. The best common choice is 12. A single bit in advance selects between sites 7 and 12 and recovers the optimal mean *for each triple*. It saves exactly $3/50$ expected reads under uniform seams at every tested precision. Under the [old literal tariff](campaign58_observations.md#three-disclosure-dates-on-two-actual-rings) even a five-bit address and response package per read values the saving at only $3/10$ bit. This is cheaper than paying a fresh bit of advice on every use. The full triple declaration costs seven bits if used separately. Under preinstallation each read would cost only its response.

Moving the first or the third cut by one never forces opposing first sites. Five of the hundred moves of the middle cut do so at each precision. For example the roots at $(0,0,1)$ and $(0,1,1)$ are uniquely 12 and 7. Both have known-seam price $43/16$ at the lower precisions and $509/128$ at four. On a fair hidden choice between the two seams, asking 7 first costs exactly $1/16$ extra. This is an edge comparison with the old and new cut positions public, not a simultaneous message for all possible moves.

### Three successive advice minima and a price for binary transmission

[Prediction](fiftynine/northrelay.md) · [Enumeration](fiftynine/northrelay.py) · [Policies on the 125 seams](../artifacts/campaign59/northrelay.json) · [Replay](../test_composition59_northrelay.py)

Follow the [earlier advice convention](campaign58_observations.md#three-disclosure-dates-on-two-actual-rings). The sender knows the seam triple. It sends a message before each of the first three reads and may disclose the full context afterwards. Each message depends only on the seam triple, independently of replies. The receiver can use all earlier messages and replies. Require minimum expected depth separately at every seam triple. Count the number of distinct message histories through each date.

| Precision | Through one | Through two | Through three | Number with full functional disclosure | Mean if the first two reads have no advice |
|---|---:|---:|---:|---:|---:|
| 1 through 3 | 2 | 7 | 13 | 16 | 3.00375 |
| 4 | 2 | 7 | 16 | 85 | 4.218041015625 with first site 12 |

These first three cardinalities are exact **simultaneously**. The first concealed pair in the lower-precision row is 7 then 12 whatever the reply, globally optimal. At precision four freeze the former best hidden first action 12. The optimal next action is 7 on either reply. This gives an upper bound without that freeze. For these two specified policies the premium over fully informed service is exactly .38 reads each, of which .06 is the first commitment.

For a fixed history the legal common addresses are the intersections of the optimal root sets. A constant must stop when others stop, assigned special address 15. It can wait until disclosure for the actual answer. Exhaust every named root and each subsequent ordered vector of optimal actions in breadth-first order, with two choices of earlier reply and then four. Record the seam families admitting each complete schedule. For a fixed number of dates it suffices to cover all families by such sets. Contained sets can be removed. For each remainder choose a family with the fewest options and branch on the covering set that contains it. This gives the three lower bounds independently.

A depth-three solution by itself can have **nine** different two-date prefixes. For a simultaneous solution the forced first roots are 7 and 12. Enumerate covers with the minimum number of two-date prefixes over these roots. For each such cover restrict all three-date schedules to these chosen prefixes and solve the final covering problem again. Stop at the independent lower bound if attained. Any overlap is resolved by assigning a family to one containing schedule. Its earlier messages are determined by the prefixes. The archive gives full schedules and membership masks, with families sorted lexicographically by the increasing lists of infeasible masks.

**Five fixed-width bits are necessary and sufficient across the three dates** when all three history counts must be minimal. This price excludes any later disclosure. The returned policies have three and four children at the first split, then at most three at any second split. Widths $1,2,2$ suffice. Four bits would require widths $1,2,1$ because seven histories must descend from two, then split again. At precision four the resulting capacity 14 is already below 16.

At the lower precisions three particular tests block a four-bit scheme. Their lists of infeasible masks and unique optimal first sites are
\[
  (160,2176)\to7,\qquad(4128,5120)\to12,\qquad(4608,20480)\to12.
\]
Only these tests become constant after a no at their respective first sites 7 or 12. After a yes the last two need disjoint address sets $\{5,10\}$ and $\{9,14\}$. Thus three of the seven second histories must serve just one test each. Even with two children at each of the four other histories, this serves at most $3+4\cdot2=11$ distinct depth-three schedules after removing unnecessary duplicates on the single tests. Thirteen are required. This is a timing cost. Buying four bits in advance can simply name one of at most sixteen depth-three schedules, without the early cardinality constraints.

### Three decisions on one four-input controller

Keep the [original two lists and raw Gray return](campaign58_observations.md#a-four-input-return-to-the-digits). Enable only entries 785, 809, 852 of 189 and 916 of 190, corresponding to sites $0,1,2,8$ and bits $a,b,c,d$. At precision four keep every seam triple having minimal obstruction 263, and test either no additional request or one *fixed* request at sites 10 through 14. Check all sixteen corners by direct interpolation for each. The four physical switches and original enabled cost remain the same. The fifth mark, when present, is an external condition. A receiver must acquire it separately if hidden.

| First cuts, fixed site | Decision | Lists starting at 189 | Starting at 190 | Terms correcting the raw Gray reading | Residuals after 189 |
|---|---|---:|---:|---|---:|
| 000, none | $abcd$ | $18/16$ | $24/16$ | 1,3,4,8,13 | 2 |
| 000, 10 | $abc\lor cd$ | $22/16$ | $32/16$ | 1,3,4,7,8,12,13 | 3 |
| 002, 11 | $(a\lor b)cd$ | $22/16$ | $24/16$ | 1,3,4,8,14 | 2 |

These exhaust the three distinct tables. Pay one list, then another exactly when both answers remain possible. A residual is the pair of outputs indexed by the last bit. Retaining its rank is sufficient at this boundary. Different pairs require distinct states if a later query can ask either continuation without recovering the earlier bits. The middle case adds the constant yes response to constant no and the last bit. It needs two bits for that contract despite using the same four physical edits. In a stopping protocol that releases the answer immediately, only the last-bit case actually continues. The correction terms are the unique Boolean expansion of target XOR original on the four independent variables in order of increasing mask. This comparison preserves list identity and measures arithmetic work independently of list count.

## Selective directory use and the first sensor commitment

Use all 17,986 requests on 2,580 distinct keys from the [paid lookup experiment](campaign58_movement.md#paying-the-entire-directory-and-revisiting-the-deadline). Keep the frozen layouts and revised construction charges. In both mixed offers the records all belong to request type $(8,5)$. Route only that existing request type to a directory gate. At the gate compare the low $j$ bits of the third key to the installed key fields by wiring. Pay one per opening, including misses. A direct replay of starts 8,193 through 12,288 gives 805 eligible requests. They are the requests still above 8,192 after eight shortcuts with five odd letters. To reconstruct the key, evolve the numerator correction $z$ by $z\mapsto 3z+2^i$ on the $i$th odd step (index $i$ counts **all** letters from zero), unchanged otherwise. Take $z\bmod243$.

| Capacity | Pages alone | Installed key suffixes | Gate width | Hits | Misses | Total |
|---|---:|---|---:|---:|---:|---:|
| 1424 | 235603 | 176 | 0 | 42 | 763 | 235880 |
| 1424 | 235603 | 176 | 1 | 42 | 448 | 235565 |
| 1424 | 235603 | 176 | 6 | 42 | 0 | **235117** |
| 1488 | 235299 | 149,176,179 | 0 | 129 | 676 | 235208 |
| 1488 | 235299 | 149,176,179 | 7 | 129 | 0 | **234532** |

The per-hit and per-miss tariff can be substituted directly. Keeping only the type route already wins at capacity 1488, whereas one residue bit is necessary at 1424 for this layout and unit lookup price. Six or seven give the first perfect screen on these requests. Additional logic needs pricing. With $r$ installed addresses, direct equality gates use $rj$ bit comparisons, $r(j-1)$ binary ANDs and $r-1$ binary ORs for $j>0$, tapping existing fields without duplicating them. If copied elsewhere the literals would require $rj$ additional bits. Charging a positive test fee on the 805 type matches consumes the savings after $486/805$ or $767/805$ per gate invocation with the perfect screen. A separate paid classification on every request would have to be cheaper yet. These mixed wins at the declared public route price do not overturn the earlier impossibility when all requests are charged.

On the same [fee calendar](campaign58_movement.md#paying-the-entire-directory-and-revisiting-the-deadline), let the total number of fees 4, 5 or 6 become public **after** the last available sensor at position $t$. Earlier readings must already have been made, and we minimize the largest number of installed sensors along a path. Each duration separately requires six. They can all use 3,4,5 before disclosure through $t=5$. The four-fee horizon can then add 6,7,8 and both longer horizons can add 7,8,9. At **$t=6$** the horizon of five forces the unique panel omitting 6. Every four-fee optimum needs 6, so a six-sensor commitment is impossible. The union 3 through 9 suffices thereafter. The archive checks all positions 0 through 15 by enumerating every inclusion-minimal hitting set, respectively 7,6,5 choices, taking unions of their early parts and completing each horizon with minimal extra cost. This is a fixed announcement calendar. An adaptive decision to stop purchasing according to observed fees is a different search.


## Small certificates on the ten-switch inverse

In the [physical inverse problem](campaign57_marktails.md), $x$ is a ten-bit input and $y=\sum 2^i w_i x_i\bmod 2048$. The stored reading includes the extra output bit. Test a degree-four inverse over $\mathbb F_2$ on the actual image. Each signed choice is permitted by a pair of earlier marks. Rebuild the legal masks by the integer trace recurrence $u=(2,1,-7,\ldots)$, $u_{i+1}=u_i-4u_{i-1}$, with signed menu at $t$ equal to $\pm(2^{t-j}u_j-u_t)\bmod 2^{t+1}$, $0\le j<t$.

**A group of equivalent readouts.** Complementing chosen inputs negates their weights at the cost of translating the output by the sum of the old weights on those positions. Translation by a multiple of 512 is an affine permutation on eleven bits. The highest sign can always be changed. Flipping the second highest sign by itself would require translating by an odd multiple of 256. Such a three-bit increment is generally nonlinear, so test this sign separately. There is also a reflection. The triangular odd system gives a unique subset $A$ of the nine low positions with $\sum_{i\in A}2^i w_i=-1\bmod512$. Complement these inputs and negate the entire output as well. The resulting sign pattern changes *outside* $A$, and the outputs differ by bitwise complement followed by a translation divisible by 512. Thus the same inverse degree is available in both directions. The high sign and reflection preserve the actual signed-mark menu. The subset $A$ is unchanged when the second-highest sign changes, since that coefficient changes by a multiple of 512.

For the LVII tail $(761,225,239,7,3,15,11,7,3)$ test every possible low extension. Retain the degree-four obstruction for each full ten-bit word, and where present one on the translated nine-bit slice when the first input is one. The archived hexadecimal certificate marks a subset of input rows. Take their XOR in every output monomial of degree at most four, including the constant. Every such XOR vanishes, but the input XOR recorded alongside is nonzero. This is obtained by eliminating the monomial evaluations, carrying the input and the entire row selection within each pivot. The test rechecks these assertions independently by evaluating every selected row literally. This method keeps all cross-slice compatibility requirements. Testing the two slices separately may discard them. The old nine-tail passes degree four and fails three, and [the extension at 1673](campaign58_observations.md#clean-expected-depth-under-a-persistent-cap) still passes degree five.


All twenty low extensions fail already on the translated nine-bit slice. Testing both signs at index eight directly and then taking the two proved symmetries gives 160 distinct excluded ten-switch words. The unrestricted optimum remains four or five. The scope of this reduction is the specified tail and its sign images.

### Five-coordinate suffixes with rotated supports

Keep [the fixed signed suffix at length 223](campaign56_facetreset.md), the exact two parity counts and the [LVIII modular supports](campaign58_observations.md#clean-expected-depth-under-a-persistent-cap). Let $v_i$ be the highest retained moment at position $i$, and $z_i$ the projection onto the old five-row supporting normal. After assigning the letter at position $i$, set $m=i-1$. For each $j=m,m-1,m-3,m-6,m-10$ use the normal
\[
  (v_j-v_{j-2})z-(z_j-z_{j-2})v.
\]
It rotates the support until two columns of the same parity coincide. Test both sides of the residual against the exact parity-count support. This support comes from sorting separately within each parity. Begin with every letter negative, increase letters in decreasing order of their weight to maximize a prescribed total, and reverse to minimize. An infeasible residual cannot have any descendant.

For omitted 26 the first extra rejection is at position 200. At 193 the number falls from 5,093 to 5,019. At 191 previous exclusions propagate to 12,812 candidates from the original 12,930, then 129 more fail, leaving **12,683**. With 89 omitted the same intervention removes **none** through 198, where 16,126 remain. This negative transfer is specific to these directions. The missing integer feasibility test and all-six-coordinate 225–623 bracket are unchanged.

## Certify the hidden address only on the long paths

[Forecast](fiftynine/turnthree.md) · [Policy](fiftynine/turnthree.py) · [Path checks](../artifacts/campaign59/turnthree.json) · [Physical replay](../test_composition59_turnthree.py) · [Full list lower test](fiftynine/renewals.py) · [Two dates](campaign58_choices.md#unequal-service-menus-on-the-same-walsh-list)

Use three independent physical inputs. As in LVIII the aim here is worst-case service for arbitrary choices of these inputs. At each date use the **same ordered refresh list** of $n$ slots. Pay $3np$ in total, before any clue tariff. The public $j$ can have a stale posted value all three times. On the second and third dates an additional outsider $k\ne j$ can also be stale. Both stale values may be wrong concurrently and either may be correct. The one transient lie is shared across raw queries and all exposed refreshes at all dates. In the main experiment the outsider persists, but is hidden even at date three. In the controls reveal $k$ at date three in two protected bits, or instead renew the hidden $k$ independently at the third date.

### Why learning can pay without an extra letter

Install **one** refresh at $j$. For exact service charge four truthful raw reads on date one with verification, six with exposure. A longer first service certifies the spent lie and costs at most one extra. On the remaining two dates the sharp raw allowance with the lie still available is **19**. The mechanism is the following split at date two.

* A truthful branch with no certified outsider takes at most eight. At date three use the old eleven-read strategy ignoring the posting.
* Any longer truthful branch, up to ten, certifies the outsider by a **provably wrong** posted bit. At date three use a nine-read strategy knowing $k$.
* Any branch exceeding its corresponding bound certifies the spent reply error. It uses at most twelve. Six honest raw reads suffice on date three, so the two-date total is at most eighteen in that event. If the lie was spent already on date one and this is known, use the two six-read policies immediately.

Here is an explicit proof of the split. [The physical bit](campaign53_interfaces.md#computing-the-walsh-choice) is $[u_0=u_3]$ times the indicator that at least one of two selected ORs is zero. The relevant half is determined by the common endpoint value. Always start with the two endpoint reads. If they differ, repeat both until a contradiction, using one deciding read there. With a contradiction the lie was spent so that four honest cell reads in the correct half suffice. If the first two agree, the other equal pair is impossible under one lie. Consequently **a certified product one needs no further placement questions**. For a certified product zero check equality by repeating the endpoints until a contradiction and deciding it. When a contradiction in the cells already proves the lie spent, the original placement is correct.

A single unknown OR can be certified by seeking a positive cell and repeating that cell once, or by reading both cells twice if the initial search found neither. An inconsistency spends the lie and one can reread truthfully. With all answers honest this costs at most three for a one and four for a zero.

1. If $j$ is in the selected half, use its refreshed bit, treating even a verified answer as exposed. On a zero check it by reading its two cells once. On a one certify the mate first. If the mate is one then check $j$ with its two cells. An inconsistency with the exposure spends the error, and the two ORs or the remaining uncertain OR can be read honestly. This whole case costs at most eight truthful or nine robust reads. It works with **both posted ORs arbitrary**.
2. In the opposite half at most one posting can be false. If a posted zero exists, certify that OR first. A refutation identifies $k$ and makes the other posting trustworthy. A confirmed zero decides the product. If both postings are one, look for a positive cell at each address **before repeating either positive**. On a failed search certify the zero by reading both cells again, identifying $k$. The longer order costs two placement reads, up to two for the first search, four for the second absence, and two placement repeats. When both searches succeed two final repeated positives suffice. A discrepancy allows direct honest inspection.
3. At date three with known $k$, the first case above is unchanged. In the other half at most one specified group needs a test, and only when its mate is positive. Hence nine robust reads suffice.

The [finite check](../artifacts/campaign59/turnthree.json) exhausts all four endpoint pairs, all sixteen raw half patterns including any unattained ones, every applicable outsider and wrong or correct posting, and every position of the lie. Only the half selected by the true equal endpoints is needed in this reduction. With unequal true endpoints, an apparent equal pair must have spent a lie. A product-one answer already succeeds, and product zero triggers placement verification. When the initial answers differ, a discrepancy identifies the true placement before any OR is read. No information is inferred from failing to find a wrong posted value.

### A lower bound preserving the same outsider

Keep a separate row for every refresh multiplicity at each of the four physical addresses. As in [LVII](campaign57_choices.md#why-these-are-exact), one verified or three exposed copies suffice. Use the archived one-stale raw game at **each** list and suspect set $S$, with $T(S)$ the minimum truthful depth among robust strategies and $L(S)$ the unrestricted worst depth. Refreshes outside the suspect set may all be truthful. A subgame with just one stale value is allowed even on dates two and three.

First charge $T(\{j\})$. For any $S$ containing $j$ and at least one outsider add
\[
  T(S)+\min_{k\in S\setminus\{j\}}L(\{j,k\}).
\]
Choose a worst truthful second service on $S$. At least one $k$ in that set still fits. Give it away to the third service. Maximizing over $S$ therefore gives a lower bound even with a late clue. For the renewed control one instead adds $T(\mathrm{all})+L(\mathrm{all})$.

With persistence and no clue also test a legal second-service posting $g$ of weight two or three and all refreshes reporting $g$. Force truthful paths to have true ORs $g$. Every $k$ then remains possible at the end of such a path. Include as **spent** alternatives each true vector $g\oplus e_i$ of allowed weight with zero refreshes at $i$ or just one exposed copy there. These alternatives are legal, and downgrading an unspent alternative to spent only weakens the lower bound. On this raw root $(X,U)$, with $U$ consisting of $g$, use the truthful depth and add $L(\mathrm{all})$ for date three. Now take the maximum with the late-clue lower test, minimize over lists of each size, and take the lower envelope of $r+3np$. The archive retains all public $j$ separately.

### Sharp tariffs

Each entry gives **all supporting vertices** $(n,r)$ before clue charges. The computed lower hull is identical for every public $j$. Individual budgets above the lower envelope need not be tight.

| Service | Persistent hidden outsider | Renewed hidden outsider | Persistent outsider identified for date three |
|---|---|---|---|
| Exact, verified | (0,29), (1,23), (4,13) | (0,29), (4,13) | (0,29), (1,23), (4,13) |
| Exact, exposed | (0,29), (1,25), (3,21), (8,13) | (0,29), (2,23), (3,21), (8,13) | (0,29), (1,25), (5,17), (8,13) |
| Unit loss, verified | (0,11), (2,7) | same | same |
| Unit loss, exposed | (0,11), (4,7) | same | same |

The other attainments use the [LVII one-service trees](campaign57_choices.md#why-these-are-exact) at the following simultaneous truthful and unrestricted bounds. The single lie can increase the latter service cost at most once. If a date exceeds its honest cap the lie is known spent.

* With no list use 8 and 9 at date one, then ignore the posting for 10 and 11. For unit loss use 2 and 3, then 4 and 5. Refreshing all four addresses verifiably or doubling them under exposure gives 4 and 5 throughout. At unit loss refresh one entire half, doubled under exposure, for 2 and 3. These are the [LVIII endpoint policies](campaign58_choices.md#unequal-service-menus-on-the-same-walsh-list).
* Two exposed slots, $j$ and one opposite, give 6 and 7 initially, then 8 and 9 at either later date. Each selected half has one exposure and can ignore both postings by step 1 above. Doubling $j$ gives the three-slot policy, improving the first service to 4 and 5. A discrepancy in that double gives two honest cell reads for $j$ and two placement reads at the first date. At later dates one can simply use the first copy.
* For the late clue, double $j$ and spend one exposed slot on **each** outsider. Agreement at $j$ makes the second game a triple with one exposure each, attaining 6 and 8. At date three use the revealed singleton's exposure for 6 and 7. A discrepancy at $j$ takes at most four reads because all outsiders' exposures and the placement reads are honest. If the second game exceeds six, all future exposures are true and the two placement reads suffice. Thus the last two services together cost at most thirteen. Four truthful reads initially give seventeen.

Renewing the outsider at fee $p=4/3$ costs two extra raw reads with verified writes. At fee one the extra cost is one with exposed writes. The two-bit clue changes the exposed optimum by **at most $4/5$ raw read**, attained at $p=8/15$ by the table. No positive premium for that clue is justified with verified writes. This is a fixed-list comparison with the clue coming only on the last date.

**What the long path does not buy.** The [eight hard roots](campaign58_choices.md#certifying-the-refreshed-ors-changes-the-entire-exposed-tariff) still occur if a service on three exposed slots must certify the opposite refresh itself. In that one-service subgame they cost eleven instead of nine. Our two-date continuation asks for service, and only the long paths have to supply a proof locating $k$. At $p=1/2$ eight exposed slots already achieve the sharp **25** while certifying every refreshed OR by service end. Agreement certifies the double, and a discrepancy is repaired with honest cells. To certify before raw reads instead, every selected address needs a triple by the old weight-two/weight-three indistinguishability pair. Force all such writes honest to obtain the verified lower envelope at triple the list size. Majority attains it, giving **$55/2$** at this fee. This one price comparison leaves other intermediate final-certification fees open.

## A third short message on the next Primegame register

Use [the same game](campaign57_horizons.md#primegame-advice-before-a-choice-of-horizon) at freezes $(64,33)$ and $(128,64)$, with two denials and the permanent null action. Advance the fourteen-rule register through step 90,112 and take each consecutive block of 128 disjoint 128-step windows. On the block starting at **73,728** the sum of profilewise optimal worst costs is 41,293 for the short service and 82,784 for the long one. The preceding block at 57,344 gives the old 40,445 and 80,541. Preserve each individual ceiling.

As in LVIII shorten the right endpoint of an acceptable interval of replacement dates by two unless the null is allowed, in which case take $h-1$. The intended common replacement then survives both denials. Two windows conflict when the shortened intervals are disjoint at some first loss date and applicable horizon. Pairwise intersection suffices for intervals and hence for the full boxes of obligations. Every displayed message count has a clique and a proper coloring of the same size in the [archive](../artifacts/campaign59/renewals.json).

| Signal | 57,344 joint, advance / reached | 73,728 joint, advance / reached | 73,728 short when reached |
|---|---:|---:|---:|
| None | 3 / 3 | 4 / 4 | 3 |
| Parity of $P_5$ | 2 / 2 | 4 / 4 | 3 |
| Exact $P_5$ | 2 / 2 | 3 / 3 | 3 |
| Parity of $P_{96}$ | 3 / 3 | 4 / 4 | 3 |
| Exact $P_{96}$ | 1 / 3 | 2 / 4 | 3 |

Here $P_i$ denotes cumulative priority. In advance remove conflicts whose endpoints give different replies. For a reached clock keep *all* conflicts at dates earlier than the clock, since the decision at such a loss cannot use its reply. The old three-clique 22,13,4 survives both reached 96 controls. Under the old reached parity at five only its edge 22 to 4 remains, and the exact clock at five removes that edge too. On the new block these three names have no remaining mutual edge under those reached signals. A **different** short clique 62,20,0 is extended by 2 to a joint four-clique. Long service alone needs just two labels.

**What should be sent first?** In the new block partition the four archived joint colors of sizes 41,3,34,50 into the first two separately and the last two together. These are exactly the three short colors. Send $00,01,1$ for short service. If long service is needed, refine the last by one bit to $10,11$. Both the message cardinalities and the two-bit worst length are optimal. The short implementation sends 172 bits across the 128 windows. We do not claim mean-length optimality.

No first letter equal to the parity of $P_i$ works with at most one more letter at **any** of the 128 possible advance dates. For each such choice restrict the joint graph to equal parities. The remaining graph admits a binary reply exactly if it is bipartite. Propagating both colors from a representative of every component and checking every edge rejects all 128. On the old block the same check succeeds at 79 dates but no parity alone suffices even for the short client. Giving away a parity measurement and charging for both later replies would be a different tariff.

**Paid return to the physical chart.** The [check](../test_composition59_renewals.py) reconstructs the ordinary and divided offers on the three varying coordinates of the [66-address chart](campaign57_wirebills.md#why-three-and-all-equality-cases). Install 7 and 52 first for direction 15, then 8 and 53 for direction 14. Their physical units have the common factor 49. The nuisance at coordinate zero can keep $x_0+x_{14}+x_{15}$ fixed. This freezes every other address. Even a three-clique therefore requires both direct copies of each bit to survive one erasure. A four-clique still needs exactly **four** installed addresses. The first pair can finish the short service on 84 windows using letter one. On them the second pair is needed only for a long request. On the remaining 44 it is needed already on the short request. With either client alone allowed to demand worst-case protection, the common installation must contain all four. An exact *advance* 96 clock for joint service needs only the first pair on the new block. That price doubles when the clock is reached rather than granted early. The protected public clock, if supplied, is priced here separately from the four installed addresses.

## What are the new deep connections between the recurring lines that the past campaigns revealed?

1. **A certificate can be conditional on work already spent.** The third Walsh service recovers the price of an identified outsider after a long second session, even though no valid transcript can always identify the outsider. In Primegame the apparent converse is real. A short label split can be completed in one more bit, yet *no* parity is a permissible first letter of an optimal joint two-bit service. Transfer the long-path rule to the ring experiments by granting a seam bit only after an expensive reply. In reverse require the Walsh receiver to fix its second-query panel on all earlier ties, then compare the eight hard roots to the current late-certification optimum. A saving obtained only by inferring damage from a correct posting is invalid.
2. **Moving to an adjacent digit is a stronger intervention than adding a bit of measurement precision.** On the two outer rings one step of the middle cut can force a different first question. Four precisions give the very same first-bit price, even as the number of complete tests grows. On the odd ray the same signed perturbation after a common prefix buys a seventh bit of boundary memory, with no change in the measured branch derivative. Test all common prefix lengths with both signed shifts and the wider band. In reverse freeze the same first action across adjacent cuts, then vary the earlier domain under which the history was legal. Equality on either complete menu would defeat a transfer of the other line's premium.
3. **Endpoint and intermediate incidence can be compared quantitatively.** At triple quota the number of protected positions gives a general bound on temporal movement. Changing the quota by one produces an impossible launch, even on an ordered ternary chain, while both endpoint matches still exist. Ask whether an analogous count of protected obligations bounds the duration of moving between equivalent directory layouts, including the cost of displaced keys. In reverse allow a separately charged reserve edge for an old layer before the first assignment swap. The failed unit example distinguishes a reserve used on a displaced layer from paying for a second blocked slot.
4. **Which aggregate transfers to the next service?** The five-address harmonic witness needed a disconnected set at optimal directed price. Treating every connected component as a complete candidate missed that intervention. On shifted bands the union of the two answers likewise misses legal continuations although their joint names suffice. Test whether retaining the common cross-component XOR in a disjoint exchange construction lowers the simultaneous harmonic threshold. In reverse compare signed-band decisions under a bitwise union and an installed table of the *pair*, keeping the measured 80 failures as controls.
5. **The amount paid per reset is independent of the amount paid per decision.** A ten-bit rotation description wins once and loses after every flush at the first unequal-stream deadline. In the [Green calibration](campaign59_greencal.md) a powered setting makes a single membership informative, while the implementation can have a large table and a separate reuse charge. Transfer the periodic and irregular calendar bounds to the reinstatement of a calibrated table when its cache is lost. In reverse require the chronological code to learn the unknown persistence from paid adjacent observations before installing its Rice parameter. The old $e=0$ test excludes a win by simply retaining the higher-persistence schedule.

## Research omissions and constraints

### Policy restrictions

None affected the seven assignments in this chapter.

### Interrupted investigations

The first second-block lift diagnostic rejected a check that kept the base exponent fixed after changing progression. It now includes the level shift in the final exponent and replays the full prefix. A separate direct congruence replaced the slower bit lift. The support-rotation search stopped at the previous frontier positions by design. Its surviving branches remain open.

### Mathematical obstacles

The exact harmonic minimum concerns the two outstanding B phases separately. No proof of a simultaneous strict exchange decrease or of minimal cyclic cost at the directed optimum follows. The degree-four ten-switch test excludes the specified tail family only. A translation by 256 at the second-highest sign cannot be assumed affine, so that sign was checked separately. Neither retained five-coordinate integer projection is settled. The six-coordinate bracket and old recovery depth remain controls.

The temporal upper and lower bounds do not give the largest finite gap at each depth. Zero temporary capacity lacks the positive-capacity clearing argument. The Walsh service comparison holds for fresh physical words with persistent suspect names. The full exposed price for requiring the refreshed list after each service at every fee remains open. Static thresholds for the prime register come with no proof of mean-length minimality or of performance outside these two blocks.

### Technical limitations

The tests use paced CPU 13. Timings are not physical execution prices. The two matching renewal calculations use a slower bit lift and a direct lift, with an extra affine pruning bound in the second run. The two matching ring calculations use labelled recursion and recursion with inactive variables compressed and identical incidence columns identified for pricing. The posted code uses the faster versions. The chronological expected costs use a stationary polarity law, deterministic boundaries and fixed code parameters. A data-dependent reset can bias the observed run lengths. Gate prices in the directory comparison condition on the request type being available. Exact observation count, setup, bit cost and terminal certification are independent charges.

### Scope deviations

The two-step odd-ray test leaves unobserved intervening public phases unconstrained. It samples legal finite cylinders and cannot establish infinite-orbit frequencies. The second reference analysis classifies the stated height library and chosen consistent continuations. It does not impose a new first-success policy or give a theorem on convergence. The third ring's added mark is a fixed request in the four-input controller, with no free fifth actuator assumed. The three early messages depend on cuts alone. Under complete concealment through two reads at precision four we optimize the second address conditional on first using 12, the best first action for a one-read delay. The unrestricted two-read optimum at that precision remains open. Extension to larger rings, arbitrary deadlines, changed code parameters and all earlier unfinished integer branches remains prospective.
