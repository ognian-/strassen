# Which damaged readings may use the same decoder?

[Integer question six](campaign58_plan.md#six-integer-questions) · [Prediction log](sixty/planar.md) · [Joint computation](sixty/planar.py) · [Certificates](../artifacts/campaign60/planar.json) · [Return to the fourteen movement terminals](campaign60_planar_angle.md) · [Independent checks](../test_composition60_planar.py)

On a population of 132 signed chord coordinates the original marked square and two extra readings can correct a single **unannounced substitution**. A fixed bank of linear maps can use one map per pair of possible bad slots if rational coefficients are allowed. But sharing even the cheapest pair requires a 136-bit denominator. The largest denominator needed for any individual slot is 38. A controlled change of apparatus on the [cap-thirteen movement line](campaign60_planar_angle.md) makes denominator two suffice for optimal pairing, while naming the bad observation itself becomes impossible without extra information.

The permanent question has three parts. Does an extra reading restore the *lattice* after a replacement? Can a decoder be selected before learning the loss? How expensive is its implementation on actual scalar readings? Here they admit different tests.

## The physical population and the two checks

Retain the [earlier matched population](campaign55_diagonals.md#the-common-experiment) with all lower marginals fixed. Subtract a reference. Expand the signed difference in the noncrossing chord basis on $2p$ slots and put each chronological parity mask on its own first positive shortcut representative. The rows are sums on occupied $X+Y,X-Y$ diagonals, and also $X+2Y$ at $p=8$. Keep their marks, intercepts and signs. Write $n=132,429,1430$ respectively. Install the original first $n$ independent rows modulo two as the square $A$. Append the [two literal entrants](campaign57_binthree.md#all-three-change-counts) $u,v$. Number these $n+2$ positions from zero and write $P=[A;u;v]$. Extra purchases or pivot replacements below come from the physical catalogue.

Unmarked ring totals alone cannot recover the lattice. Even the number of rings through the first $4^p$ sites is at most $1+2^{p-1}$, below $n$ on each board. The earlier [binary check on the actual rings](campaign56_binpairs.md#acquiring-a-real-bin) gives ranks $32,64,127$. Keeping the addressed signed rows but reporting just the absolute value of each *difference* still confuses $x$ with $-x$. Each finite pair of signed examples can be put on nonnegative integral populations by adding one sufficiently large common baseline before reference subtraction. The linear inverse required here works throughout the signed lattice. We do not give the selector extra information from an input-dependent baseline.

Put $d=|\det A|$ and
\[
  G=(duA^{-1},-d,0),\quad H=(dvA^{-1},0,-d).
\]
The archived $z$ has $\gcd(G_z,d)=1$. Set $a=H_z/G_z\bmod d$ and $W=(H-aG)/d$. Every entry is integral by the two-row minor identity. The two relations $G,W$ form an integral basis. Indeed $W$ has last coordinate $-1$ and the remaining generator $G$ is primitive. Also $P$ spans the full integer row lattice since $d$ and $G_z$ are coprime maximal minors. The [reconstruction](sixty/planar_receiver.py) computes $G,H$ and three further entrants together. It uses exact modular lifts with a common binary inverse and a checked bound on both absolute-sum norms of $A^{-1}$.

Suppose $y=Px+t e_i$ with $t$ an arbitrary integer. If $t\ne0$, the line of $(Gy,Hy)$ identifies $i$ whenever $(G_i,H_i)$ is nonzero and the lines are distinct. If $t=0$ no repair is needed. Conversely, two proportional columns give a nonzero rational error difference supported on those two positions in the column space of $P$. Clear denominators for an integral ambiguity. The two checks therefore test *address visibility*. An observer with just one nonzero scalar check on several possible slots cannot distinguish their arbitrary nonzero integral errors. A common multiple gives the same residual at each. Reducing the pair to any fixed finite modulus also hides every multiple of that modulus.

## The price of one common linear map

Given a list of possible bad slots, an exact linear map $D$ must obey $DP=I$ and $D e_i=0$ on every slot in that list. These conditions suffice. They follow separately by varying $x$ and $t$. Even a finite collection of affine maps with arbitrary selection after seeing data must have one map covering each entire individual fault model. Otherwise the integer points $(x,t)$ are covered by finitely many proper affine subspaces. Taking a nonzero defining affine form for each and multiplying gives a nonzero polynomial vanishing on the entire integer grid, which is impossible by induction on the number of variables. This argument imposes no restrictions on a selector beyond its finite menu of affine outputs.

For a denominator cap, a map of denominator $b$ means an integer matrix producing $bx$. With exact signed inputs obeying the model the last division is exact. A strictly integral linear inverse requires $b=1$. Quotienting the population row lattice by surviving rows amounts to projecting the relations onto the missing slots. This is the presentation by all installed rows modulo the full relation basis. Thus
\[
    g_i=\gcd(G_i,W_i),\qquad C_{ij}=G_iW_j-G_jW_i=(G_iH_j-G_jH_i)/d.
\]
At a single missing slot the quotient is cyclic of order $g_i$. At two slots the first Smith factor is $\gcd(g_i,g_j)$ and the product of the two is $|C_{ij}|$. Consequently the least denominator for the pair is
\[
                    b_{ij}=\frac{|C_{ij}|}{\gcd(g_i,g_j)}
\]
when the minor is nonzero. Zero means no finite denominator. Three slots leave fewer than $n$ rows. In particular with a numerical cap $b$ and all $g_i\le b$, the least number of preassigned maps is the number of possible slots minus the maximum matching size in the graph of pairs with $0<b_{ij}\le b$. Assign each slot to one covering map for necessity, then realize a matching and its remaining singletons. This is a cap on each map's least denominator. Requiring a single common multiple would replace the inequalities by divisibility conditions.

### Exact screening by angular order

Only the last $G_i$ is zero. Compare its price directly with every other position. In the rest let $x_i=H_i/G_i$ and $m=\min_{G_i\ne0}|G_i|$. Sort by cross products. A tied neighbor detects failure. For fixed $i$, look rightwards at $j$ in this order. The denominator for this $j$ and every later $k$ has lower bound
\[
            \frac{|G_i|m(x_j-x_i)}{d g_i}.
\]
It is safe to stop only after this exceeds the best current pair. The [actual screen](sixty/planar_receiver.py) uses integers only. Repeat on the eligible subset $g_i=1$ for comparison.

| Signed dimension | All slots | Rational branches | Integral slots considered alone | Largest $g_i$ | Cheapest pair of slots | Denominator bits |
|---:|---:|---:|---:|---:|---|---:|
|132|134|67|78|38|16, 37|136|
|429|431|216|255|1,368|352, 353|759|
|1,430|1,432|716|656|2,874|822, 1034|3,245|

At 429 the best pair restricted to integral singleton slots changes to 261 and 354 and costs **761 bits**. At 1,430 the restricted best pair is 308 and 479 and the exact denominator increases within the same 3,245-bit width. In all three unrestricted populations even the **first** merger needs over a hundred bits beyond the largest individual denominator. At the largest size the ordered screen evaluates 22,877 pair prices out of 1,024,596 possible pairs, with the others certified by the monotone bound.

At 132 the cheapest pair already consists of eligible slots. The smallest denominator is $60123480732845339796902779524424785274793$. Even one obstructed slot rules out a finite collection of purely integral affine maps for the whole population. Selecting an integral decoder after a **new physical purchase** is the different [LIX contact experiment](campaign59_binkit.md). Here the possible maps act directly on the received vector. We distinguish them from nonlinear syndrome correction followed by a fixed inverse on cleaned data.

## The angle test

A second price of changing the calibration concerns locating a corrupted slot in a noisy directional measurement. Keep access to the exact original readings for the decoder. Permit only a positive common gain $r$ on the second coordinate of the **locator** $(Gy,Hy)$. The line of a nonzero error is independent of its sign and magnitude. The zero-error case needs no locator. At bounded angular uncertainty reliable identification requires strictly less than half the smallest projective gap. At equality the two witnesses reach a common bisector.

For each adjacent pair in circular projective order put
\[
  a=G_iG_j,\quad b=H_iH_j,\quad c=|G_iH_j-G_jH_i|.
\]
Positive gains preserve that order. A closest pair is adjacent since otherwise a shorter arc contains another point. With $r=e^s$, minimize the largest absolute cotangent
\[
 Q(s)=\max_{ij}\frac{|a e^{-s}+b e^s|}{c}.
\]
Each term is convex. Away from a zero its second derivative is its value, and at a zero the first derivative jumps upward. At a positive candidate $t=r^2$ the derivative sign on an active nonzero term is $\operatorname{sgn}((a+bt)(bt-a))$. Thus two active derivatives bracketing zero, or a zero derivative on an active term, certify the global optimum. Intersections reduce to ordinary rational equalities between signed affine functions of $t$. The [calculation](sixty/planar_angles.py) uses floating point only to propose the active terms. It tests all neighboring lines at exact rational $t$ and checks both derivative signs. The archive reports floors after multiplication by $2^{32}$, with the exact terms naming the certificate.

| Dimension | Active pair at gain one | Original worst cotangent | Optimal squared gain | Optimal worst cotangent | Active pairs at optimum |
|---:|---|---:|---:|---:|---|
|132|0, 43|5,178.394|3.22371|2,935.540|0, 43 and 69, 111|
|429|149, 195|224,708.481|40.42017|45,213.669|102, 170 and 149, 195|
|1,430|759, 1072|1,384,706.004|22.90210|410,770.104|251, 319 and 212, 376|

All three exact optimum certificates have two active pairs with strictly opposite derivative signs and a nonsquare reduced squared gain. The pair determining the narrowest angle at gain one differs from the cheapest shared denominator on **every** board. At 1,430 even that original angular pair leaves the active set at the optimum. The table displays rounded values of the certified cotangents and squared gains.

For an optimum with strictly opposite active derivatives and nonsquare rational $r_*^2$, the best excess at diagonal integer gain height $L$ is $\Theta(L^{-2})$. Indeed locally $Q-Q_*$ is comparable to $|r-r_*|$, by the active derivatives and bounded slopes. Write $r_*^2=A/B$. For $r=a/b$ near the optimum, $|Ba^2-Ab^2|\ge1$ forces $|r-r_*|\ge c/b^2$. Conversely among $0,r_*,\ldots,Nr_*$ modulo one two differ by at most $1/N$. This gives $1\le b\le N$ with $|br_*-a|\le1/N$. The same lower bound forces $b\ge cN$. Take $N=\lfloor L/(r_*+1)\rfloor$ so that both gain numerators fit. The proof gives the exponent, with constants dependent on the actual algebraic optimum.

On the [six-swap movement return](campaign60_planar_angle.md#rational-calibration-has-a-fourth-order-loss), two optimal arithmetic assignments instead attain a rational calibration in one case and an exact fourth-order precision law in the other. The difference is visible in the derivative of the angular price. A stationary nearest comparison can make the loss quadratic in the gain error. A transverse tie makes it linear.

## The first arithmetic obstruction at four and five replacements

Fix the two old entrants and then the first two or three of the [actual four-loss insurance list](campaign60_horizons_integral.md#a-physical-four-loss-stock). Purchase exactly those $k=4$ or $5$ rows. Drop any $k$ old square positions. The new problem keeps every outgoing set and fixes the arriving physical addresses. It extends [LVII's four-row chart with specified losses](campaign57_binthree.md#four-changes-with-a-specified-pivot) along a different direction. The case $k=5$ already has nearly fifty trillion candidate drop sets at the largest size.

For each extra entrant $w$ use the same operation as for $H$ to make a relation with coefficient $-1$ on its own position. Together with $G,W$ these are a primitive basis by eliminating each new position. Project to the $n$ old positions. Each position now has one signature in $\mathbb F_2^k$ and one in $\mathbb F_3^k$. An outgoing set fails the corresponding local rank test if the signatures there are dependent. This works even when $3\mid d$, as can happen on the first two squares. Reducing $dA^{-1}$ without first taking the primitive relations would give a different test.

To compute the full joint distribution, let $N_{ij}(m)$ count the $m$-subsets of old positions with ranks $i,j$ in the two fields. For actual subspaces $U,V$ let $h(U,V)$ count positions lying in both. Then
\[
 \sum_{\dim U=a,\,\dim V=b}\binom{h(U,V)}m
 =
 \sum_{i\le a,\,j\le b} N_{ij}(m)
 {k-i\brack a-i}_2 {k-j\brack b-j}_3 .
\]
The last factors count superspaces of the two spans by passing to each quotient. This triangular system has diagonal one. The [implementation](sixty/planar_flats.py) enumerates reduced row echelon forms, multiplies the two incidence matrices against the common table of position multiplicities and solves the system using integer arithmetic. It retains all $m=1,\ldots,k$. With fewer losses there are still $k$ added rows. At exactly $k$ losses the repaired board is square.

| Dimension | Arrivals | All outgoing sets | Full at two | Full at three | Full at both | Sign of joint excess |
|---:|---|---:|---:|---:|---:|---|
|132|228, 234, 205, 210|12,082,785|3,836,671|6,815,957|2,226,643|positive|
|132|228, 234, 205, 210, 222|309,319,296|100,927,596|175,994,093|57,154,592|negative|
|429|486, 474, 456, 442|1,391,641,251|423,624,929|774,206,148|236,559,063|positive|
|429|486, 474, 456, 442, 477|118,289,506,335|35,611,789,916|66,967,357,320|20,395,133,387|positive|
|1,430|746, 1750, 1519, 1644|173,503,885,555|24,325,540,323|97,649,998,402|13,745,881,359|positive|
|1,430|746, 1750, 1519, 1644, 1738|49,483,308,160,286|7,750,504,647,289|27,839,288,833,428|4,365,677,311,445|positive|

Here joint excess is the count passing both tests minus the product of the two single-test counts divided by the total. The sign changes with the number of purchased rows at 132. At 1,430 with five arrivals the excess is negative for each loss count one through four and positive at five losses. There is no uniform correction sign. Of 7,750,504,647,289 binary survivors in the full five-loss experiment there, **3,384,827,335,844** fail at three, or about 43.67%. Across the six full-size tests the fractions range from 41.96% to 44.16%. Multiplying the marginal rates at the largest size would miss the true joint count by more than five billion. The [archive](../artifacts/campaign60/planar.json) retains the signed excess multiplied by the number of tested sets so the check is integral.

The first old positions $0,1,2,3$ on each of the smaller two boards reproduce the [actual ternary null vectors](campaign60_horizons_integral.md#a-physical-four-loss-stock) despite full binary rank. The archive also gives the first odd determinant among consecutive losses in each window length. These are ranks at two primes and selected actual integer indices. No unit minor is inferred from passing both tests.

## What are the new deep connections between the recurring lines that the past campaigns revealed?

* A physical **area** gives an arithmetic denominator after division by the first Smith factor. Discarding radial magnitudes changes the observable to a projective angle. They have separate optima. The transfer from the pivot search to movement predicts the precise obstruction to one decoder serving two slots. Returning the six-letter design brings an additional requirement, angular separation even after the arithmetic price is met. Next allow one late rescaling chosen only after advice. Test on both arrangements before allowing a general positive definite form on the two Catalan checks.
* The joint rank table is a weighted inclusion-exclusion calculation on a product of two subspace lattices. It uses the actual pairing of projections at each position. Exchange the pairing on a single hidden slot pair next, keeping every one-field statistic fixed. Test whether any affected binary survivor must lose its ternary direction. In reverse ask the [middle-layer panel](campaign59_middle.md) to predict which exchanges change its index-three count.
* A common relation supplies the large coefficients of an entire damaged inverse through shared binary partial sums. The [implementation comparison](campaign60_planar_bits.md) certifies an integer circuit even with unbounded signed inputs. Return the construction to the determinant-two system before paying for storage on several terminal orders. In the other direction, test whether the same stored partial sums serve more than one Catalan loss when the damaged slot itself is still unknown.

## Reproduction

Run the following at repository root with one numerical thread. The signed board calculation uses the [earlier stock record](../artifacts/campaign60/horizons.json) and the [whole old price table](../artifacts/campaign59/binprices.json). The movement check reads [the paid openings](../artifacts/campaign60/movement_advice.json). It replays every movement including the return. The arithmetic proof uses the fixed signed orientation throughout.

```bash
python -B -m composition.sixty.planar --out /tmp/planar.json
python -B -m composition.sixty.planar_move --out /tmp/planar_move.json
python -B -m unittest test_composition60_planar
```

## Research omissions and constraints

### Policy restrictions

None affected this study.

### Interrupted investigations

The first repeat of the large-board calculation exited with status 143 while still queued. A fresh repeat completed and matched the original archive byte for byte. All three populations are included.

### Mathematical obstacles

The all-catalogue integral square, the unrestricted four- and five-purchase search, the odd-index guarantee on all of the larger insurance stocks and the least fully shared arithmetic circuit remain open. The local joint test attributes failures at two or three exactly in the stated families. Other primes can still obstruct an apparent survivor.

### Technical limitations

The coefficient tables at 429 and 1,430 are priced by rigorous projections. The fully expanded circuit checks cover 132. Addition counts ignore word width, workspace, memory traffic and construction time. The precision law on the Catalan observer treats a diagonal gain. The movement theorem allows any common real invertible matrix. Finite tests are reproducible computations without proof-assistant certification.

### Scope deviations

The extension chooses actual arriving addresses and varies every outgoing set, preserving the earlier search with unrestricted entrants and its stated restrictions separately. The new error game uses an arbitrary substitution at a single slot. The movement return pays for a specific pair of excursions and both retraces of the first opening. It leaves unrestricted movement and shortest-route prices under hidden damage to a separate study. The angular readout asks for the class itself, a stronger demand than selecting an adequate recovery map.
