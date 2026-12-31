# LX · Recovering a sign word when a mark is absent

[Horizon report](campaign60_horizons.md) · [Predictions](sixty/horizons.md) · [Implementation](sixty/horizons_sensors.py) · [Data](../artifacts/campaign60/horizons_sensors.json) · [Replay](../test_composition60_horizons.py)

## An odd half-period theorem

Keep the [mixed interval instrument](campaign59_spirallimits.md#even-length-without-a-sign-mark) on a cyclic sign word $x$ of even length $n$. Observe the final product and, for even $j,k$, all lags of
\[
  \sum_i M_j(i)M_k(i+t),\qquad M_j(i)=\prod_{r=0}^{j-1}x_{i+r}.
\]
The goal is the word up to cyclic shift and simultaneous sign. The hidden sign is one operation on the whole word. The individual mixed readings retain their numerical signs.

**Theorem.** Let $n=2d$ with $d>1$ odd. Normalize the final product to positive by multiplying $x_i$ by $(-1)^i$ if needed. This is possible since $d$ is odd. It multiplies each even interval by $(-1)^{j/2}$ and respects the desired orbits. Take the periodic prefix $a_0=1$, $a_{i+1}=a_i x_i$. Mark the half-period positions $t$ where $a_t=a_{t+d}$ and form the binary polynomial $b(T)$ of that subset of $0,\ldots,d-1$. The menu recovers the orbit whenever the subset is empty or full, or when
\[
                 \gcd_{\mathbf F_2[T]}(b(T),1+T+\cdots+T^{d-1})=1 .
\]
This covers **every** sign word at $2d$ for each odd prime $d$ where 2 generates the nonzero residues. Indeed the orbit of each nontrivial $d$th root under squaring then contains all the others. A nonzero binary polynomial of degree at most $d-1$ vanishing on one is forced to be the full sum. No assertion about infinitude of these primes is used. At $d=7$ the test covers 98 of 126 nontrivial subsets, leaving genuine omissions even before considering $4\mid n$.

Write $A_i$ for the unnormalized Fourier coefficients of $a$ on $2d$. Recall two consequences of the even readings. The power vector $|A_i|^2$ is determined up to a common swap $i\leftrightarrow i+d$. Also, for each lag $l$, with $W_i=A_{i+l}\overline{A_i}$ one knows
\[
                        W_i\overline{W_j}+W_{i+d}\overline{W_{j+d}} .
\]
For clarity, the four prefix offsets are $0,j,t,t+k$. When both lengths are odd, matching like parities recovers the same product using even lengths. Thus the available entries are exactly those with even total parity. Zero extension and Fourier transformation give the average of the unrestricted fourth-order table and its simultaneous half-shift. This includes the displayed Gram matrix. At lag zero combine it with the known ordinary prefix power sums on half-pairs to recover the Gram matrix of their differences, hence the power vector up to one swap. Normalize competing words by that swap.

Set
\[
  B_t=(a_t+a_{t+d})/2,\qquad C_t=(-1)^t(a_t-a_{t+d})/2.
\]
These partition the half-period into signed supports. On the cyclic group of order $d$, their transforms are $A_{2j}/2,A_{2j+d}/2$. If one support is empty, the powers force the same property on any competitor. The original word then has period dividing $d$, and the [odd-length inverse](campaign59_spirallimits.md#a-connected-support-and-an-explicit-inverse) applies after division by two of the repeated observations.

Otherwise the polynomial condition makes **both** transforms units at every nonzero frequency modulo any prime over two. In fact their reductions are equal there since $B+C\equiv1\bmod2$. Reduction preserves the distinct odd-order roots by separability. The zero-frequency sums have opposite parities. If one vanishes, only one frequency is missing. To see recovery directly, move it to frequency zero. The Gram column at $i=d$ for $l=1,2$ gives $W$ up to one unit per lag. Therefore the competitor's Fourier ratios on $1,\ldots,n-1$ are a geometric progression by lag one, and lag two comparing $1\to3$ with $n-1\to1$ makes its common ratio an $n$th root of unity.

### Ruling out a second reflection

Suppose now all frequencies are present. Interchange the two halves if necessary so that
\[
                    z_j=A_{2j+d}/A_{2j}
\]
has positive valuation $v$ at $j=0$ at the chosen prime over two. All $z_j,\bar z_j$ with $j\ne0$ are units. In these coordinates the transform pair can be read in either order. The spatial sequences still have disjoint support and $\sum_j A_{2j+d}\overline{A_{2j}}=0$.

At lag $d$ the two vectors in the Gram formula are conjugate. Its real Gram data determine the vector up to an orthogonal map of the real plane. The half-shift conjugates it, so the possible vectors are just $\pm W,\pm\bar W$. This holds also on a real or an imaginary line by the same conjugacy constraint. An odd translation removes the common minus. Thus $z'_j=z_j$ throughout, or $z'_j=\bar z_j$ throughout.

In the second case use lag $2h$ for any $h\ne0\bmod d$. The half-ratio of the two lag entries at $2j$ is $w_j=z_{j+h}\bar z_j$. In the competitor it is $\bar w_j$. The known Gram data include the separate rank-one Grams of $W_i+W_{i+d}$ and $W_i-W_{i+d}$, by adding and subtracting half-shifted columns. Each vector is thus known up to a single unit. At even indices the product of the first vector with the conjugate of the second, divided by $|W_{2j}|^2$, is
\[
                         1-w_j\bar w_j+w_j-\bar w_j .
\]
The competitor conjugates this quantity but can only multiply it by a common unit. All these numbers lie on one real line through zero in the complex plane. The real part at $j=0$ is nonzero since $z_0$ has positive valuation. Equating slopes without division gives
\[
 (w_j-\bar w_j)(1-z_0^2 z_h\bar z_h)
     = z_0(z_h-\bar z_h)(1-w_j\bar w_j).
\]

Suppose some $z_j$ is nonreal. Write $t_j=z_j/\bar z_j$ and let $s$ be the minimum valuation of $t_j-1$ over $j\ne0$. All $t_j$ reduce to one, so $s>0$. For any two different nonzero indices $j,j+h$ the left parenthesis involving $z_0^2$ is a unit. The last factor on the right reduces to zero. Consequently $t_{j+h}-t_j$ has valuation **strictly greater than** $v+s$. Pick $j$ attaining the minimum and compare it with $-j$. Since $t_{-j}=1/t_j$, this makes $t_j+1$ have valuation strictly greater than $v$, and the same follows at every nonzero index. But now in the orthogonality identity
\[
                0=\sum_j\widehat C_j\overline{\widehat B_j}
\]
each conjugate pair away from zero contributes $|\widehat B_j|^2(z_j+\bar z_j)$ of valuation greater than $v$, while the zero term has valuation exactly $v$. This is impossible. The reflection therefore agrees with the unreflected choice.

Finally return to lag one on $2d$. Since all half-ratios agree, the competitor's sum and difference vectors must use the same common unit as soon as both have a nonzero entry at one common index. Index zero works because the half-ratio there has nonunit modulus squared at the chosen prime. Indeed it is $z_0$ times a unit, using that frequency 1 is opposite an even nonzero frequency. The competitor's consecutive Fourier ratios thus differ by a fixed unit around the cycle. This forces a shift and one global prefix sign. Adjacent products remove that sign, proving the theorem.

**Scope of the test.** The binary support condition is checked on the actual word, as a sufficient condition for uniqueness among **all** competitors. The proof does not require the decoder to know the subset first. It also handles the singular case allowed by the condition. It leaves more general spectral zeros, and lengths divisible by four, outside this argument.

## Direct enumeration and the first damaged menu

[The cyclic census](sixty/horizons_cyclic.cpp) uses $y_i=x_i x_{i+1}$. These are exactly the even-parity necklaces. Integrating gives $x$ up to sign, and $\prod_i x_i=\prod_{i\ {\rm even}}y_i$. Each even interval is a consecutive product with stride two in $y$. Complementing intervals with the known terminal sign reduces the list to lengths through $n/2$. Group by a few necessary correlation values. A key need not be collision-free since a surviving pair is tested against every length pair and every lag. The signed zero-length column is included. This does not assume any nonzero spectrum.

No collision survives at **any even length through 26**. At 24 this includes 349,716 necklaces, with 34,611 residual pairs after filtering. At 26 there are 1,290,872 necklaces, with 88,562 residual pairs. Thus the first unsettled length by the two arguments together is 28. For an independent population check, averaging fixed words over shifts $j$ gives
\[
  \frac1n\sum_{j=0}^{n-1}2^{g_j-[n/g_j\text{ odd}]},\qquad g_j=\gcd(n,j).
\]
An odd repetition forces even weight on the repeating block, an even repetition does not.

Keep the terminal sign protected, buy individual scalar readings before seeing the record and permit repetitions. Before answering allow at most one transposition of the purchased labels followed by a known omission of one report. A disclosure of the transposition **after** answering is useless. With disclosure beforehand this is just a single erasure.

* At two no further purchase is needed. At four one sum suffices without loss and two copies suffice with loss, regardless of the swap.
* At six there are eight orbits. Up to identical response columns the four available nonconstant readings are $A=(0,2,0),B=(2,2,1),C=(2,2,2),D=(2,2,3)$ in length, length, lag order. Without erasure two suffice even with a hidden transposition. At one erasure disclosure in time costs **three**, for instance $A,B,D$. Late disclosure costs **four**, for instance $A,A,D,D$. Enumerating multisets of fewer than four rejects respectively $1,4,10,20$ choices. Constant columns cannot improve this lower bound, since the adversary can omit and swap only the other readings.
* For an explicit failure, the $y$ records $----++$ and $--+--+$ have the same terminal sign. Their triples $A,B,D$ are $(-2,2,-2)$ and $(-2,-2,6)$. Interchange the last two reports for the first history only, then omit the third in each case. Both visible pairs are $(-2,-2)$, but an immediate answer to the continuation asking for $D$ must differ. Six is the first extra price in this even-length instrument.

## Buying the frequency connections on actual rings

Retain the [two physical diagrams](campaign59_spiralfield.md#a-late-unit-and-two-actual-integer-diagrams) of prices 665 and 680, on the 10,752 band at step $q+7$. Their margins are still $+6,-19$ respectively, with 113 signed pairs and three erased starts, both origins kept. Only 665 therefore has the early stock. The archive uses **all 1,894 actual signed starts** of that early purchase at origin one, reconstructing their 14 parity bits by scalar shortcut iteration on the integer labels. At $q+8$ both inherited stocks fit. The earlier order-21 issue, the true-label signs and the old costs 947 and 959 per side with insurance are unchanged.

There are two graphs at different stages. On the prefix Fourier support the [signed inverse](campaign59_spirallimits.md#a-connected-support-and-an-explicit-inverse) needs exactly $|S|-1$ ratios to integrate phases along edges once ratios on the pure axes are available. For each displacement $h$ the auxiliary vector of ratios is itself recovered up to one common phase by $|E_h|-1$ complex entries on a tree of its rank-one Gram. Losing a whole link requires at least $|E_h|$ edges for $|E_h|>1$, by minimum degree two, attained by a cycle with a parallel copy at size two. These are counts of **derived** entries, conditional on using edge integration. An actual scalar lag report is a different purchase.

For the literal two-round experiment keep all diagonal lag packets. In the second round one edge buys all fourteen lags for one pair of lengths. At each active frequency the packet transforms to a product of the two coefficients. Dividing by the known positive diagonal gives the relative phase. Thus the edges induced on the active lengths at each frequency must be connected to integrate every Gram that way, and this condition suffices. For arbitrary phases a disconnected component can be rephased separately. The following minima are for this connected-graph rule. Other inferences exploiting binary signs directly may be cheaper.

The active sets $C,N,H,L$ for orders $1,2,7,14$ are computed by ordinary and alternating sums and constancy of $c_i+c_{i+7}$ or $(-1)^i(c_i-c_{i+7})$ on the seven positions of an interval column $c$.

**Calibrated lengths 0 to 7.** Across 25 support patterns, $H=\{1,\ldots,6\}$ and $L=\{1,\ldots,7\}$. Within $H$, the sets $P=C\cap H,F=N\cap H$ cover $H$. Also $C=P\cup\{0\}, N=F\cup\{7\}$. Order $H$ along the three consecutive parts $P\setminus F,P\cap F,F\setminus P$. A path plus attachments of 0 to $P$ and 7 to $F$ uses seven edges, optimal by connectivity. To lose **any one entire off-diagonal packet**, close the path to a cycle and join each extra vertex to both ends of its respective subpath. Six cycle edges and four attachments are necessary too, by the minimum degree on $H$, on 0 inside $C$, and on 7 inside $N$. The full scalar prices are $14(8+7)=210$ and $14(8+10)=252$, before charging the terminal sign separately.

**Hidden sign, even lengths only.** Across eight support patterns $C=\{0,2,4,6\}$ and $H=L=\{2,4,6\}$, with $N\subseteq H$. Three edges suffice without damage, ordering $N$ consecutively first. With one packet lost use the triangle on $H$ and two edges to 0. If $|N|=2$, repeat the pair internal to $N$. This costs five edges or six in the exceptional case. Four edges within $H$ are necessary in that case, since the indicated pair must be doubled and the third vertex needs degree two. Prices including the four diagonals are 98 undamaged and 126 or 140 under damage. A pivot-star purchase, priced alongside each witness, has a different failure rule when all contacts of a pivot are disabled. The packet prices here give no protection against corruption of a diagonal, a whole pivot, or more lost physical starts.

### Earlier discrimination on the 1,894 true starts

Now keep the actual binary words as the only possible histories, first up to rotation and then up to rotation and simultaneous sign. Buy every diagonal and the terminal answer as before. In round two allow repetitions of a whole mixed packet. A **single** unknown transposition of two labels anywhere in that round is followed by one omitted scalar. Compare disclosure just before and just after the answer. The active lengths are 0 through 7 or just 0,2,4,6. All reported costs here are additional to the 112 or 56 diagonal scalars and the terminal.

| Target | Distinct histories | Tied pairs after round one | Timely packet price | Late packet price |
|---|---:|---:|---:|---:|
|Calibrated|188|230|1|3|
|Hidden sign|94|34|2|3|

These prices are for one fixed second menu before seeing round one. The two hidden mixed packets $(2,4),(2,6)$ suffice with timely disclosure. Under late disclosure there is a **unique** winning three-packet multiset in this problem, adding $(4,6)$. Thus the 98-scalar cost plus terminal survives that label failure on these particular hidden histories. Calibration needs 154 scalars plus terminal under late disclosure, less than the 210 for undamaged integration on general phases. One winning menu repeats $(1,2)$ three times. Of the 4,060 multisets of three calibrated packets, 198 work. All 406 multisets of two fail.

The first lag is directly addressable. Order distinct mixed packets lexicographically by length pair, then their lags from zero. On the undamaged record the **last** new split in that order is lag 8 of $(1,2)$ for the calibrated words and lag 3 of $(2,6)$ for hidden sign. Actual starts attaining those delays are respectively the radius and index pairs $(10752,1024),(10752,2104)$ and $(10759,10),(10766,918)$. In contrast, on the calibrated starts $(10752,3725),(10752,824)$ a single $(1,2)$ packet cannot rescue the answer after a hidden swap. Exchange its labels 2 and 11 on one history and 3 and 10 on the other. The reports coincide even before the omission. The labels here are scalar lag indices, not word bits.

**Proof of the finite prices.** For every pair tied in round one, concatenate the purchased lag rows and test whether a transposition or identity on each of the two histories can leave at most one mismatch. More than five original mismatches forbid this. For fewer, only the disagreeing positions need be considered. In relative coordinates the permutation has transposition length at most two. If a position agreeing initially is moved, delete that position from its cycle, joining the predecessor to the successor. This cannot increase its transposition length or the number of mismatches. Indeed two matches on the affected edges imply that the joined edge matches too, and otherwise restoring the fixed position already gains one match. Thus [the enumeration](sixty/horizons_lags.py) covers even exchanges with any of the agreeing reports. With early disclosure ordinary distance two suffices.

**When a single choice fails collectively.** On the hidden menu 26 diagonal classes are singletons and 34 have two alternatives. With timely disclosure the three useful packets $(2,4),(2,6),(4,6)$ fail individually on disjoint sets of 2,1,3 of these ambiguous classes. Every other packet fails on all 34. Any two classes therefore share a good packet, while choosing one class from each of the three exceptional sets gives exactly **six minimal triples** without a common choice. A binary hint selects between two packets if a request is promised ambiguous. Asking to pay zero on the 26 resolved classes requires a third message, the empty panel. This gives a literal instance of the [joint repair question](campaign60_plan.md) with the sides exchanged. Each obligation is a pair of word histories requiring distinction. The lack of a common decision occurs one level higher, on triples of obligations.

The [adaptive calculation](../artifacts/campaign60/horizons_lags.json) selects the second menu after learning the diagonal class, with the same late swap. Calibrated prices 1,2,3 apply on 57,2,1 classes and cost **2,066 packets across the 1,894 starts**. Hidden prices 0,1,2,3 apply on 26,20,13,1 classes and cost **1,856 packets**. In the first problem retaining each class's own optimum needs at least 5,1,1 menu names in the respective tiers. In the second the counts are 1,3,2,1. To verify these minima collect for each packet multiset the classes it protects at that tier, remove dominated sets and cover the required tiers by branching on any uncovered class. So either installation takes exactly seven names if sent by an observer seeing only the diagonal class, or **three fixed bits** besides the shared menu book. The comparison with a common nonadaptive menu presumes intact diagonals in both cases.

**Returning a name to the stream.** On the [earlier unequal flush prices](campaign59_rotpair.md) with 482 and 56 resets, attach one independently requested late menu name to each reset, using a fixed three-bit field. The floor excesses at the first successful stream dates change from $-17,-8$ to $1429,160$. If a single menu is applicable to the entire stream a one-time field gives $-14,-5$ instead. This is a separate header intervention with the original [control and run lengths](campaign59_renewals.md#a-paid-flush-on-the-two-unequal-streams). A name is not a reading or a purchase of its physical lags. If the receiver sees the diagonal itself, no separate field is owed.

### The same cross term is a graded octonion observation

There is a direct connection to the [nonlinear Hodge translation](campaign60_horizons_integral.md#in-three-nuisance-directions-a-nonlinear-choice-beats-every-affine-one). Use the [historical basis](fiftyseven/horizons_geometry.py) with the three low-to-high bits naming a unit. For $X(z)=(z_2z_3,z_1z_3,z_1z_2)$,
\[
 r\cdot(X(u+v)+X(u)+X(v))=\det(r,u,v)
 =[(e_re_u)e_v\ne e_r(e_ue_v)]
\]
over the binary field. The first equality follows by expansion. The [calculation](sixty/horizons_assoc.py) performs both products on all 512 triples. There are exactly 168 disagreements. The scalar is the **graded reassociation sign**. It is also the squared associator norm divided by four for these basis inputs only. It is distinct from the ordinary signed three-form on imaginary inputs. A linear correction in $X$ does not change this scalar. In the reverse direction, any two vector functions producing the same polars with zero constant differ by a linear map, so this table recovers the *odd family* of normal-plane choices without selecting its particular $t$.

Return to the 34 actual hidden-sign ambiguities left by the diagonal. From the sign word $x$ put $y_i=[x_i\ne x_{i+1}]$ and give position $i$ the three-bit name $z_i=y_i+2y_{i+1}+4y_{i+2}$. These names use only simultaneous-sign invariant data. At one fixed direction $1\le r\le7$ and lag $k$ use all fourteen ordered triples $(r,z_i,z_{i+k})$. Compare the sum of reassociation bits with two other observations. Both products have basis name $r\oplus z_i\oplus z_{i+k}$. Sum their **left** coefficients in these respective basis directions, or their **right** coefficients, before taking any absolute value.

* With the reassociation bit, all lags at direction 3 or direction 6 each resolve exactly the same 28 pairs. Every other direction resolves none. All six remaining pairs split under **each** of the original mixed packets $(2,4),(2,6),(4,6)$. Thus the unresolved sets for these two instruments are disjoint.
* Reverse the order of the three name bits at all positions, keeping $r$ fixed. The polar table merely reindexes its directions by that bit reversal by the determinant identity. With that choice lost, **all 34 pairs** collide on the full polar table. In particular one public order bit is enough to restore the previous 28 distinctions and zero is insufficient.
* Each ordered coefficient channel by itself, even at any single fixed direction, separates all 34 pairs when allowed its full set of lags 1 through 13. A single scalar does not suffice. The following prices are in **summed coefficient observations**. They do not price a mixed lag, a complete octonion product or a Julia decision as that scalar.

| Ordered product | Clean minimum | One loss and timely permutation | One loss and late permutation |
|---|---|---|---|
|Left|$(1,2),(1,4)$|$(1,2),(1,4),(3,6)$|$(3,5),(3,5),(2,4),(2,4)$|
|Right|$(1,1),(6,6)$|$(1,3),(1,5),(3,4)$|$(3,4),(3,4),(3,5),(6,9)$|

For the late lower bound each candidate triple must have distinct entries since no single scalar works. Every pair of its entries must separate the population even after a transposition of those two labels alone. Otherwise erase the third. Of the 91 available readings only 28 left triples and nine right triples pass this necessary test. All fail under the full allowed relative permutations. On three labels every permutation is the product of two optional transpositions, on four precisely the four-cycles are excluded. The [certificates](../artifacts/campaign60/horizons_assoc.json) keep the first failing relative permutation on each displayed timely triple, and both late winners pass every such test.

**Hide both choices.** Allow either order of the bits and either parenthesization, each fixed throughout the round, without giving either choice to the reader. Each ambiguous pair now imposes sixteen comparisons, including different choices on competing histories. Of the 91 readings no pair suffices in the clean case. Exactly 2,350 triples suffice. With an erasure, all four constituent triples must suffice, giving twelve optimal four-reading menus. All twelve fail when the transposition is disclosed too late. For every one of these installations, retaining the four available channels and allowing repeated purchases, the exact late price is **eight**. The check tests all smaller multisets and gives an attainment in each case by the same five-mismatch rule. For example install $(1,1),(1,5),(2,8),(6,6)$, then buy four, two, zero and two reports respectively. Without the four-channel installation restriction the joint late price is between five and eight. The hidden-context result distinguishes the underlying orbits and does not request the two hidden choices themselves.

### Both nominal sine placements and the late label

Keep [the two signed response spaces](campaign59_spiralfield.md) of dimensions 14 and 14 with 18-dimensional sum, from the eight positions $8i+v_i$ and marked pairs $(2,4),(3,5)$. Require the complete frequency response before learning the placement. With one hidden transposition of purchased labels and $e=0,1,2$ additional known losses the exact price is
\[
                               20+e .
\]
Disclosing the transposition first restores $18+e$. Two erasures can also compare two rival histories with one arbitrary false report each. This is recovery of a response. Diagram 5 in one placement still agrees with diagram 1 in the other, so coefficient labels cannot generally be recovered.

For the lower bound fix the omissions and let $r$ be the number of surviving coordinates. The sum space must inject, as every difference between two feasible histories is possible. Its intersection of placement images has dimension ten. On the intersection, coordinate differences span dimension at least nine. Choose two independent ones and the corresponding transpositions $s,t$ of surviving coordinates. Pairs of histories satisfying $sV=tW$ have dimension at least $28-r$. Equal original responses therein must lie in the intersection and satisfy both coordinate equalities. Indeed the relative permutation consists of two disjoint swaps or one three-cycle. This gives dimension at most eight, forcing $r\ge20$.

Use the [old twenty](sixty/horizons_origin.py) in displayed order and append 9 and 10 as needed. For each deletion set project to the two-dimensional quotient of surviving coordinates by the sum space. A transposition perturbation is a multiple of $e_i-e_j$, or of $e_i$ if its other end was lost. All candidate directions project nontrivially and distinctly up to scaling, using the zero point as one additional endpoint in the loss case. Hence differences of two perturbations cannot hide a nonzero sum-space vector. [The certificate](../artifacts/campaign60/horizons.json) verifies the projective tests in cyclotomic reductions at powers of 195 modulo 1543. Each nonzero minor at one embedding suffices in characteristic zero. It includes the phase $(-1)^{j\sum x}\zeta^{-129j\sum x}$ converting polynomial evaluations to actual sine products at frequency $j$. Forgetting this row factor before permuting can change the test.

## When three widths enter the first unequal term

Use the [four equal raw arms](campaign59_spirallimits.md#a-width-bound-without-bounded-offsets), minimum width $m$, equal ordinary powers and equal windows through $e+1$ outer letters. Let $B_r,A_r,C_r$ count one, two or three consecutive change gaps with total $r$, counting cyclic starts. Use $\delta=1-K^{-2}$ and $\theta=-\alpha^{-2}$ at the comparison point. For $3m\le e<4m$ one has the uniform expansion
\[
 \Delta\log\rho=
   \delta^2\sum_{e\le r<4m}\theta^r
                 \bigl(-\Delta A_r+(2-\delta)\Delta C_r\bigr)
        +O(L|\theta|^{4m})
\]
for raw length $L$. This controls the leading normalized term when $4m-e\to\infty$.

Indeed with $t_i=\theta^{g_i}$ the scaled slope of [the contraction proof](campaign58_horizons.md#a-uniform-logarithmic-expansion) satisfies $y_i=t_i(-\delta-y_{i-1})/(1+y_{i-1})$. To the previous quadratic part of $\log(1+y_i)$ add
\[
 -\delta(1-\delta)^2t_it_{i-1}t_{i-2}
 +\delta^2(1-\delta)(t_i^2t_{i-1}+t_it_{i-1}^2)
 -\delta^3 t_i^3/3 .
\]
The analytic expansion on the same invariant ball has a fourth-order remainder uniform per gap. Repeated-index products below $4m$ involve single gaps or pairs with unweighted spans below $3m$. Equal windows determine these counts since the span together with both boundary tests uses two extra letters. The power equality on the alternating stretch gives ordinary autocorrelation equality on the piecewise constant signs by removing the known alternating multiplier. Taking two differences gives the correlations of signed changes, whose successive products alternate signs. Therefore $-\Delta B_r+\Delta A_r-\Delta C_r=0$ below $4m$. Substitution gives the stated coefficient.

The archived pair of length 16 has ten changes on both sides, with raw $(B_3,A_3,C_3)$ respectively $(2,2,3)$ and $(2,1,2)$. The four columns are unanimous or balanced across arms, with the unanimous ones reversed. Equal four-letter decks and equal powers persist through uniform stretching. Each stretched window through $3m+1$ meets at most four original letters. On even $m$ its alternating phase is fixed by the offset. The difference in the number of four consecutive changes at distance $m$ forces the next window to split. At $e=3m$ the old pair contribution alone predicts a negative coefficient. The actual one is **positive**, $\delta^2(1-\delta)$.

Normalize at interlaced window $6m+2$ as in [the pressure calculation](campaign57_armlimits.md#two-metrics-and-both-parities). The even limit and the preceding odd limit are $R,R/\alpha$ with
\[
 R=\frac{6\alpha^2\delta^2(1-\delta)}{16F}
   K^{(60/16)\beta/(7+\beta)}
\]
for the address metric, $F=(7+\beta)\log2$. In the plane omit the power of $K$ and use $F=2\log(3/2)$. The exponent comes from the same first-order address-zero shift at change density $10/16$ multiplied by $2e$. The two limits are approximately $0.02957751,0.01225141$ in the plane and $0.00512740,0.00210882$ on the address clock. The numerical replay uses widths 2,4,8,12,16, checking both window parities and the full powers before evaluating the two prices. This identifies a new leading mechanism, without claiming a supremum in this wider regime. The old two-width supremum and its preceding odd value remain for the earlier hypotheses.

### Each fixed higher order has the same reduction

In fact let $q\ge2$ be fixed and $qm\le e<(q+1)m$. Write $C_{j,r}$ for the number of ordered cyclic strings of $j$ successive change gaps with sum $r$. Under the same assumptions as above,
\[
 \Delta\log\rho
 =\delta\sum_{e\le r<(q+1)m}\theta^r
       \sum_{j=2}^{q}(-1)^j\big((1-\delta)^{j-1}-1\big)\Delta C_{j,r}
       +O_q\big(L|\theta|^{(q+1)m}\big).
\]
To see this multiply all $t_i$ by one common complex parameter. The same invariant ball and contraction hold for its modulus up to a fixed small constant times $|\theta|^{-m}$. A geometric Taylor tail from that circle gives the indicated remainder per gap, uniformly in the period. Every term in the recursion follows consecutive predecessor indices. If some gap carries an extra power, the ordinary span is at most the weighted exponent minus $m$, hence strictly less than $qm$ for a retained term. Its entire frequency count is fixed by the common windows. To use each gap exactly once, take the linear part of the logarithm and the linear predecessor term of each successive slope, ending at the constant $-\delta$. This gives $(-1)^j\delta(1-\delta)^{j-1}$. The signed-change correlation now says $\sum_{j=1}^q(-1)^j\Delta C_{j,r}=0$. Remove the single-gap count, giving the display. Counts at $r<e$ agree directly by the same windows. If a window already spans the period, either record itself occurs as a cyclic subword of the other and equality is immediate.

This gives a controlled expansion, not a sharp envelope on the attainable counts. At a bounded distance from $(q+1)m$, use the next Taylor order as well. In that case unweighted spans of repeated terms can reach $e$, so their ordered gap counts must be retained separately.

## The odd switch pair through a much longer interval

The earlier [first-change proof](campaign59_spirallimits.md#two-higher-frequencies-recover-every-length) settles the harmonics 1 and 2 at all even switch counts $k$. At odd $k$ use the required reflected divisibility by the polynomial with ascending coefficients $(8,10,9,10,8)$. Put the four preceding quotient terms in a vector $u$, most recent first. At a new digit form
\[
                     c=k-(10,9,10,8)u .
\]
Admit residues $0,1,7$ modulo eight and put $\lfloor(c+1)/8\rfloor$ at the front. Start at zero and require all four terms zero at the end. At odd length the two first-digit possibilities correspond to $k=1,7\bmod8$.

There is an exact **two-bit lift per stage**. If $r$ digits have been accepted keep a residue for $k$ modulo $M=8\cdot4^{r-1}$. Adding $M$ preserves those digits and changes $u$ by $v$ with odd first component and all others divisible by four. Initially $v=(1,0,0,0)$. Thus the next numerator changes by $c_*=M-(10,9,10,8)v\equiv2\bmod4$. Among four lifts exactly one or two can continue. Adding $4M$ now leaves this digit unchanged, with the new change vector $(c_*/2,4v_1,4v_2,4v_3)$. This proves the induction. In particular at most $O(\sqrt K)$ odd lengths up to $K$ require final testing, including separately the lengths shorter than the prefix.

After 23 accepted digits the 17,912 remaining residues modulo $2^{47}$, together with the separate short checks, give 17,922 direct recurrence tests. The only survivor is $k=1$. Every other test fails by coefficient index 33, counting from zero. Thus **every odd $3\le k<2^{47}$** fails this necessary test, conditional on the original switch model. The sparse lift gives a density bound but does not by itself resolve the infinite lengths. The exceptional $k=1$ is the diagonal control.

## Paying for damage on installed boards

**Four releases.** On [the 224 unresolved placements](campaign59_spirallimits.md#four-releases-among-the-288-inherited-sites) every remaining set must now meet the protected sites twice to certify the exclusion after one failed protection. The minimum protecting set is the unique four-set $\{165,177,179,466\}$. This establishes at least 39 names even after one protection fails. It happens to forbid the old 39-name witness releasing 177 and 206. If both sites must remain releasable, the same certification needs **55** protections. The sets containing both 177 and 206 force their remaining two members. Their union has size 55 and meets all 224 sets at least twice. This time the old 39-name witness still applies. These are exact prices of hitting the remaining obligations, without claiming any of the unresolved 38-colorings exists. The independent physical range on the 625-site chronology remains 38–42, with earlier move floors 14,23,33,42 for retiring one through four names.

**Withholding one channel.** Keep [the nine-step menus](campaign59_spirallimits.md#where-the-mode-is-worth-telling-early), all 1,680 inputs, and every revision fee $P$. Install $h$ early mode channels. The adversary can withhold one after knowing the fee. At each fee add back the largest covered menu excess. Each candidate is affine between the original breakpoints and crossings of individual menu contributions. All extrema and regrets in the following table use those 154 endpoints.

| Channels | Worst if chosen after fee | Best fixed worst | Best fixed regret |
|---:|---:|---:|---:|
|1|457/2|457/2|0|
|2|175|197|39|
|3|159|175|548/15|
|4|159|159|0|

Use menus 2,3 for the fixed two and 1,2,3 for the fixed three. Four do not improve late choice over three since the most valuable single channel can always be withheld. For the earlier **index** damage conditions the 18-step cap 75 and 21-step caps 108,109,110 still use three and respectively four, four, three menus. With an independent orientation bit at distance six the [true index lengths](campaign59_spirallimits.md#when-the-orientation-bit-is-also-due-before-reading) remain ten or eleven. The 1,430-message joint installation retains the 1,900 hidden-order refinements versus 1,866 for local timely disclosure. None of these message lengths is a fee for revising a menu.

**Gate order.** On the [four 17-name walks](campaign59_spiralwalk.md) take ascending priority and try every distinct pair of swapped labels. Select the unique chamber satisfying all recorded comparisons, keeping the complete physical path. Of 136 swaps, respectively 41,65,61,61 change the path. The earliest changes occur at positions 14,9,9,9. The service bills are invariant even after repair, while the path labels themselves are not. This does not assign an unmeasured lookahead cost to the swapped label. The old exceptional pilot saves 19 before recognition, then loses after 116,820 paid questions. A cold restart and a setup already paid continue to be different accounts.
