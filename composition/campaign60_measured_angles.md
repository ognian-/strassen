# LX · One angular reference on every return pair

[Measured campaign](campaign60_measured.md) · [Frozen tests](sixty/measured.md) · [Old log board](campaign56_layersignals.md) · [Niven comparisons](lvii_pilot/niven_knots.md) · [Gaussian angles](lvii_pilot/gln/angles.md) · [Square addresses](lvii_pilot/gln/square.md)

Every one of 45 unit-radius cross-layer log sums once gave zero. Now let either conjugate Gaussian direction turn one layer and add one public calibration. A single real unit log distinguishes the 35 actual displacement classes, the chosen one of six split angles, its orientation and **every positive visit number**. Four visits suffice to see a substantial price difference between two universally sufficient calibrations. Marking after the two conjugate signals have been added would accomplish less.

## Before the log

Keep the ten first-return layers indexed by products of two of $2,3,5,7,11$. The angles in $E_m$ are the primitive positions of denominator $m$ in turns. Every layer observes every other one. For each unordered pair keep the multiset $D$ of all $x-y$ with $x\in E_m,y\in E_n$. The ordering can be dropped here because each layer is closed under negation. For $k>0$ its character sum is
\[
 A_D(k)=\prod_p c_p(k)^{d_p},\qquad c_p(k)=-1+p[p\mid k],
\]
where $d_p$ is the number of the two supplied layers containing the mark. This follows by separate sums at the two primes in each layer. The five incidences total four. The four odd mark frequencies recover their respective multiplicities from $(-(p-1))^{d_p}$, hence also the remaining one. All pairings of four distinct marks have the same displacement law, even before logarithmic averaging. This yields 35 classes. Naming the actual pairing on those five three-way ties would cost an additional ternary choice.

Use $z_p$ from the [Gaussian panel](campaign60_measured.md#continuous-aperture-and-two-different-lost-bits), $\xi_p=z_p/\bar z_p$ and $T_p=\xi_p^4$. On visit $j\ge1$ a fixed unknown sign $\sigma$ gives phase $T_p^{\sigma j}$. A known multiplier $\omega$ sets the physical offset. Put $Z=\omega T_p^{\sigma j}$. Before averaging, the $k$th complex reading is $A_D(k)Z^k$. Reading the first harmonic when $\omega$ is known recovers the marked power since $A_D(1)=1$. Distinct Gaussian ideal supports and infinite order resolve the six supplied angles and their powers. No real part alone at $\omega=1$ resolves orientation.

Write
\[
 P_D(X)=\prod_{t\in D}(1-e^{2\pi i t}X),\qquad
 N=|D|,\qquad H_D(X)=X^{-N}P_D(X)^2 .
\]
This polynomial $P_D$ is monic integral and reciprocal. The displacement multiset is preserved by multiplication by units of the common root order. Its nonreal roots pair under conjugation, the point zero is absent for different layers, and any half-turn contributes $1+X$. In particular $H_D(Z)=|P_D(Z)|^2$. The instrument at radius $r$ returns $\log|P_D(rZ)|$. For $r<1$ this is
\[
 -\sum_{k\ge1} A_D(k) r^k\Re(Z^k)/k .
\]
At radius one use the actual product. Our irrational phases avoid all zeros.

## A unit-radius theorem

**One public mark for all positive visits.** Set $\omega=\prod_p\xi_p$ over the six supplied angles, before choosing a layer or a visit. Then a single real log at radius one determines $D,p,j,\sigma$ up to the unavoidable displacement ties above.

For a listed place $l$, take the order at the Gaussian ideal $(z_l)$. If $Z$ has nonzero order $h$ there, $H_D(Z)$ has order $-N|h|$. At either extreme exactly one leading term has that order. For this calibration the six absolute orders are
\[
 N,\ldots,N,\quad N|1+4\sigma j|\ \text{at }p .
\]
The exceptional entry identifies $p$, and $|1+4\sigma j|$ identifies both $j$ and $\sigma$ by its residue modulo four. This is a proof of distinctness for the **named** ideal labels. The actual scalar comparison needs only the supplied reference and the finite table on a bounded visit range.

It remains to distinguish classes at the same $N$. The [enumeration](sixty/measured_unit.py) has just five equal-size class pairs. For each, the first unequal character sum is at $k=2$ and has difference of size two. In each of the five pairs the multiplicity of the mark 2 changes parity. The first coefficient in which the reversed monic polynomials $P_D$ differ is therefore $\pm1$, by the displayed log series or by the coefficient recurrence from $-XP_D'/P_D$. The highest coefficient of $H_D-H_{D'}$ is $\pm2$. At a negative-order place for $Z$ this leading term cannot be cancelled by any lower power. Use the conjugate ideal if necessary. This proves the theorem.

**Removing the mark.** With $\omega=1$ the orders determine $p$ and $Nj$, but the sign is invisible by reciprocity. To rule out two different visits $j,l$ with the same product, compare $H_D(X^j)$ and $H_{D'}(X^l)$. After the leading cancellation their difference has first coefficient $\pm2$ at drop $\min(j,l)$ since $A_D(1)=A_{D'}(1)=1$. The same order argument applies. Thus exactly the sign is lost.

**Reusing a single earlier actuator.** The same all-visit conclusion with sign holds at
\[
 \omega=\xi_{29}=(21+20i)/29 .
\]
If $p=29$, use the previous power comparison on the distinct positive exponents $|1+4\sigma j|$ of $\xi_{29}$. Otherwise the orders at 29 and $p$ give $N$ and $4Nj$. It remains to rule out equal logs at opposite signs. View $X=T_p^j$ at its negative-order ideal. By reciprocity compare $H_D(\omega X)$ and $H_{D'}(\omega^{-1}X)$. The highest coefficient difference is $\omega^N-\omega^{-N}$. Cancellation would require order at least $4j$. On clearing $29^N$ this coefficient is $2i\,\Im((21+20i)^N)$. The [integer check](sixty/measured_unit.py) finds nonzero residue modulo $p^4$ for all thirty sizes and all five other supplied primes. An integer has its ordinary $p$-order at either split ideal. This rules out that cancellation too.

Visits remain arbitrarily close in the circle for each irrational angle. These theorems do not give a single positive tolerance for all visit numbers.

## The finite price, and why the old critical pair returns

Use visits 1 to 4. A price $B$ permits adversarial absolute error $2^{-B}$ in one real log, so adjacent distinct values need separation strictly greater than $2^{1-B}$. Origins are fixed in advance and supplied exactly here.

| Radius | Calibration | Distinct readings | Smallest gap | Least $B$ |
|---:|---|---:|---:|---:|
| $1/16$ | unmarked | 840 | $6.58417\,10^{-15}$ | 49 |
| $1/16$ | quarter turn | 1,680 | $2.03124\,10^{-14}$ | 47 |
| $1/16$ | $\xi_{29}$ | 1,680 | $4.29906\,10^{-14}$ | 46 |
| 1 | unmarked | 840 | $4.10717\,10^{-5}$ | 16 |
| 1 | $\xi_{29}$ | 1,680 | $1.16492\,10^{-7}$ | 25 |
| 1 | six-angle product | 1,680 | $1.32703\,10^{-5}$ | 18 |

The two unmarked rows deliberately identify both signs. The first three rows use rational enclosures from the [two axes](../artifacts/campaign60/measured_angles.json) and [origin search](../artifacts/campaign60/measured_origin.json). For $|A_D(k)|\le k^2$ the neglected tail past $K$ is at most $(15K+16)/(225\cdot16^K)$. The [axial calculation](sixty/measured_angles.py) rounds each term down to $2^{-160}$ and includes that rounding and a slightly enlarged tail, at $K=24$. The [single mark](sixty/measured_origin.py) uses 22 terms as exact fractions.

For the last three rows expand $A_D(k)=\sum_{h\mid k} h b_h$ using only the supplied marks. An occurrence contributes $-1+p[p\mid k]$, a repeated mark $1+p(p-2)[p\mid k]$. Therefore the log equals $\sum_h b_h\log|1-Z^h|$ by the series and continuity. The [unit calculation](../artifacts/campaign60/measured_unit.json) uses 55-decimal interval arithmetic, with disjoint intervals checked after sorting and the bit inequalities tested directly. These are computational interval results. The exact all-visit injectivity argument above is independent.

**The 46 bits at $1/16$ are optimal over every choice of a single origin.** Compare $(6,10)$ with $(33,55)$ at the same visit and angular sign. Their character difference is $c_3c_5(1-c_{11}^2)$, vanishing away from multiples of 11. The leading log difference has magnitude $9\cdot16^{-11}|\Re Z^{11}|$. The remaining terms total at most $36/(16^{22}-1)$. Across the 48 signed visits put $z=T_p^{22\sigma j}$ and let $d$ be the least dot product of adjacent such unit vectors in cyclic order. Each gap is less than a half-turn, checked by the signed determinants. Some $z$ is within half the largest gap of $-\bar\omega^{22}$, so for that visit
\[
 |\Re Z^{11}|\le\sqrt{\left(1-\sqrt{(1+d)/2}\right)/2}.
\]
Computing the dot products as fractions and enclosing the two square roots by integer inequalities gives a minimum gap at most $4.932\,10^{-14}$ for **any** origin. This is below $2^{-44}$. Maximizing the lower envelope of that harmonic over $(a+bi)^2/(a^2+b^2)$ for $1\le b\le a\le16$ produced $(a,b)=(5,2)$. The actual full-board verification at this origin supplies the matching 46-bit upper bound. The [old 42 bits](campaign56_layersignals.md) concerned only the unrotated displacement classes.

A price on the reference itself changes the conclusion. At radius $1/16$ the derivative with respect to the angle in radians is bounded by $\sum k^2/16^k<.081$. Adding an origin error of $2^{-44}$ radians to the 46-bit $\xi_{29}$ report is still safe. At unit radius the smallest supplied chord for that calibration exceeds $.019$. The expansion above has $h\le2310$ and $\sum h|b_h|\le4800$ on this board. For drift at most $2^{-45}$ radians the minimum chord stays above $.018$. The resulting additional error is below $4800\cdot 2^{-45}/.018$, safe alongside 25-bit log error. These are conservative sufficient actuator tolerances, independently of acquiring a labelled visit.

## Finite clocks, marked prime ideals and aggregation

For one target layer $n=pq$, $P(X)=\Phi_n(X)$ with its symmetric normalization when taking magnitudes. At any one nonzero visit of the unmarked Gaussian angle the ten magnitudes are all distinct. Their degrees are all different, so a proposed equality of the reciprocal squared Laurent polynomials has a unit highest coefficient and fails at a negative-order place. At a primitive finite clock the conclusion can change. Reducing the ten squared magnitudes in the [integer polynomial check](sixty/measured_unit.py) gives one class at order 4, two at 6, all ten at 24, and ties $(21,22)$ and $(33,55)$ at 30. The old [directed knot test](lvii_pilot/niven_knots.md) retains signs and order separately. Distinguishing targets at one source and distinguishing sources for one target are different tasks.

For the [Gaussian prime-ideal Euler comparison](lvii_pilot/gln/angles.md#what-this-says-about-zeta-frequencies) retain the two labels above a split prime until after the phase is measured. Their log-derivative terms at harmonic $m$ and visit $j$ are proportional to $T_p^{mj}$ and $T_p^{-mj}$. If one first adds them, only $2\Re T_p^{mj}$ survives. No common displacement or later scalar log revives which one arrived first. A complex first harmonic on one marked label does. The inert ideal at a rational prime $p$ uses norm $p^2$ and phase one. At 2 the squared character also gives one although $\chi(1+i)=-1$ is the extra half-turn in the [smooth motion](campaign60_measured_motion.md).

More explicitly, on the absolutely convergent side $\Re s>1$ let $H_m(s)$ be the negative log derivative for $\Xi_{2m}$. The split contribution subtracts $\log2/(2^s-1)$ and the sum of $2\log p/(p^{2s}-1)$ over inert primes. The local polynomial log above has coefficient $-A_D(m)/m$ at the $m$th power of a complex variable. Applying this kernel over visits and retaining the rotated complex coefficient therefore weights the corresponding ideal mode by that factor. Real logs carry the paired conjugate modes. Known weights can be divided out where nonzero. Even then the unlabelled ideal sum and the original visit record are different objects. No zero-location assertion follows. The angular frequency $m$, Mellin ordinate and the integer on a square spiral have separate meanings.


## The address law, and the cost of an exact deadline

Use $x=2a$ in $[0,1]$ for the folded Gaussian angle. The [LVII address](lvii_pilot/gln/turns.md) on the primitive 24th roots up to reflection takes the values 1,5,7,11, giving Niven words $000,101,110,011$ at 15,33,55. Keep the [joint-law hypothesis](lvii_pilot/gln/masks.md#why-split-gaussian-primes-give-this-joint-law) on prime sums for every joint even residue character times the required archimedean character. Marginal equidistribution alone supplies no independence from an arithmetic address. Statements conditioned on an address use that joint hypothesis. All limiting tests below have fixed degree and boundaries of measure zero. They give no error rate for a growing query budget.

At half width and $r=2^m$, interrogate the signs of $\cos(\pi 2^j x)$ at $j=0,\ldots,m-1$. All positive means $x<2^{-m}$, exactly the condition for a positive real splitting region. First negative and all others positive means $x>1-2^{-m}$, exactly the alternating ambiguity condition. This follows by successively halving the surviving outer intervals. At any depth all sign words occur on equal intervals in reflected binary order. Deleting any one of the first $m$ signs fails to decide the real splitting test even if all later signs are available, by independence under Haar measure. This applies to this family of unshifted dyadic probes. At a finite-order zero of a cosine a boundary convention is needed.

[Actual census](../artifacts/campaign60/measured_angles.json) · [Code](sixty/measured_angles.py)

| Address | Population | Real split at half width, $r=8$ | Alternating tie at half width, $r=8$ | Coexistence at optimal width $4/15$ | First smooth failure at 9 |
|---:|---:|---:|---:|---:|---:|
| 1 | 9,732 | 1,202 | 1,207 | 630 | 4,747 |
| 5 | 9,791 | 1,244 | 1,231 | 651 | 4,894 |
| 7 | 9,820 | 1,231 | 1,212 | 663 | 4,828 |
| 11 | 9,832 | 1,192 | 1,253 | 674 | 4,794 |

The population uses all 39,175 odd split primes through a million. Signs use integer powers. New width and deadline comparisons use floating angles with separation checks. The [paired coexistence test](campaign60_measured.md#when-ambiguity-and-splitting-can-coexist) at optimal width gives 13,033, 5,628 and 2,618 incidences for $r=2,4,8$, against limiting fractions $1/3,1/7,1/15$. At $r=4$ the [smooth deadline](campaign60_measured_motion.md#the-first-unpromised-loss) $J$ equals 5 on 32,691 and 7 on 6,484, against $5/6$ and $1/6$. Retaining $m_4(x)>1/7$ leaves 9,360 cases, all with deadline 5. This uses the doubled angle rather than the old undoubled conditioning test. At $r=8$ the counts for deadlines 9 through 15 are $19263,3698,8688,2280,3841,0,1405$. If one requires $m_8(x)>1/15$ as well, the last two nonempty deadline classes are 12 and 13 with 437 and 517. The attainment of each deadline is conditional on the strip hardware specified in the smooth chapter.

### When may we stop buying masks?

The following costs are for a uniform angle, a unit price per queried cosine sign, arbitrary order and exact decisions almost surely. They are separate from a finite-prime mean and from paying the frequency itself. A dyadic threshold bit is not supplied for a non-dyadic cut.

The deadline is invariant under $x\mapsto1-x$, so the first sign is a fair bit independent of the task. Fold to $y=2\min(x,1-x)$. The remaining probes are the reflected binary digits of $y$, in other words the Gray code of its binary address. A positive/negative response is recorded as 0/1. A run of $d$ initial probes cuts $[0,1]$ into $2^d$ equal cells with codes $i\mathbin{\rm xor}\lfloor i/2\rfloor$. Conditional on a cell, the remaining probes code the independent tail $t$, traversed as $y=(i+t)/2^d$ for even $i$, and $(i+1-t)/2^d$ for odd $i$. These claims follow by where the cosines change sign. Unqueried digits remain independent fair bits after any adaptive history of distinct queries.

At $r=4$, $J=7$ precisely for $1/2<y<2/3$, apart from boundary points. At every depth $d\ge0$ one remaining cell is undecided if we query in order. This achieves **two signs on average**, with unbounded maximum. No adaptive order improves it. If an event has non-dyadic probability, a fair-bit tree after $d$ queries must retain at least one undecided leaf of mass $2^{-d}$. Sum over $d\ge0$. More generally a binary event of probability $a/b$ in lowest terms requires at least
\[
 e(a/b)=\begin{cases}2-2/b&b\text{ a power of two},\\2&\text{otherwise}.\end{cases}
\]
The lower bound follows by the same count up to the denominator depth. A single interval cut against a uniform tail attains it by reading in order.

At $r=8$ the exact price improves from $17/4$ in order to **$129/32$ adaptively**. This is a finite rational calculation plus a bound for unbounded probes. The [decision checker](sixty/measured_records.py) and [record](../artifacts/campaign60/measured_records.json) give the bounds through seven initial bits. Here are the details to reproduce the certificate.

1. The Farey labels change in $y$ at
\[
 1/4,\ 2/7,\ 1/3,\ 2/5,\ 1/2,\ 4/7,\ 2/3,\ 3/4,\ 4/5,\ 6/7 .
\]
The in-order undecided cell counts are $1,2,3,5,7,7,\ldots$, giving the first expected cost. Split at depth seven. Of 128 prefixes, seven have a nonconstant answer as a function of $t$, each a single cut of denominator 3, 5 or 7. All others have a constant answer.
2. For a finite set $S$ of possible prefixes and a specified answer per prefix, let $D(S)$ be the sum of prefix costs over $S$. Use zero if all answers agree. Otherwise take $|S|+\min_j(D(S_{j0})+D(S_{j1}))$ over remaining prefix bits which split $S$. One upper strategy takes the **entire function of the tail** as answer, then resolves each remaining binary cut with mean two later bits. This gives $(502+14)/128=129/32$. It requires only the code and the two answers at a nonconstant cut.
3. For a lower bound let $D_t(S)$ instead give the tail for free when pricing the prefix bits and integrate exactly by cutting at all answer changes. The true cost must still pay for any tail bits used. At a node before a first tail query, compare ordinary prefix recursion with the lower bill for starting tail work. That bill is at least $|S|+u(S)+\int D_t(S)\,dt$, where $u(S)$ counts varying prefixes. Everyone pays the first tail bit, and each varying prefix costs at least two tail bits total even if the prefix were given. At a node with just one varying prefix, at least one response has non-dyadic probability, so also impose $2|S|$. States $S$ here are prefix subcubes.
4. Strengthen this bill by trying tail indices 1 through 7 individually. Pay one bit, then average the two conditional lower bounds. Within each branch use the same prefix recursion. At the next tail request lower-bound its continuation by the conditional integral of $D_t(S)$ plus $\sum_{i\in S}\max(1,e(p_i))$, where $p_i$ is the branch probability of its first answer. A constant profile needs no further bits if the whole node is determined. For a first index $j\ge8$, the conditional probability of an initial interval differs from its length by at most $2^{1-j}$ since the cosine sign alternates in complete runs. One conditional probability per varying prefix is non-dyadic, the other dyadic. The latter must have denominator at least 32 since the original denominator is odd and at most seven. Thus the mean **remaining** cost per varying prefix is at least $63/32$, in addition to the first tail query. These bounds allow unlimited future indices.
5. The extra local bound below resolves the remaining common branch. With it the lower calculation reaches $129/32$. All products in this decision certificate are rational. The conditioning on the whole tail in $D_t$ is only for a lower bound. No upper policy has it for free.

**The two-comparison branch.** For prefixes $73,74,86,85$ in that order, after the first tail bit is one, the four answers minus ten are
\[
 [s<2/7],\quad 0,\quad 1,\quad [s>2/3],\qquad s=2-2t .
\]
The two remaining prefix bits name these rows as $00,01,10,11$. The mean price is exactly three. Reading both prefix bits first attains it. Starting with either prefix bit forces a non-dyadic answer probability on both branches, hence costs at least three. Starting with the first sign of $s$ has the same lower bound.

For any later sign of $s$ the two outer intervals each have strictly intermediate conditional probabilities on both branches. Each outer interval has one dyadic branch and one non-dyadic branch. If the dyadic branches differ, the total answer is non-dyadic on both sides. If the dyadic branches agree and the sign index is at least three, the middle interval meets both signs since its length $8/21$ exceeds the longest constant run $1/4$. Thus the two dyadic probabilities cannot both be $1/2$. By the bound $e$ the average remaining sign bill, first giving the prefix for free, is at least $(4+1+3/2)/8=13/16$. The remaining prefix bill, even giving $s$ for free, averages $1+(8/21)/2=1+4/21$. Indeed the outer intervals each need one prefix bit, the middle needs a two-bit conjunction. The sum exceeds two. At sign index two, one branch is the union of the outer quarters. There the answer selects between two independent prefix literals, so no first question suffices on either response. The other branch has non-dyadic answer probability. This proves the local claim and closes the adaptive lower bound.

The distinction can now be sent back to [the masked mirrors](lvii_pilot/gln/masks.md). A finite list that decides the half-width splitting question can fail to predict the first broken multiplication for a positive population, even under the same underlying angle law. The unlimited-query result uses that law, rather than a promise to solve the task for a pre-enumerated finite dictionary.


## A measured loss on the actual square spiral

The previous experiments used a Gaussian point supplied by its prime norm. Now use the [physical square convention](lvii_pilot/gln/square.md). A position is $i^s(r+it)$ with $1-r\le t\le r$, $s=0,1,2,3$, and integer label
\[
 n=c+4r^2+(2s-3)r+t,\qquad c=1,2 .
\]
Keep side and radius. The coordinate norm is $r^2+t^2$. The [old result](lvii_pilot/gln/square.md#which-addresses-coincide) distinguishes the two square roots of $T=\chi^2$ by parity of the valuation at two of this coordinate norm. Equivalently a folded pair has one nonpositive and one positive $t$. A sign of side position in that pair is a physical mark. All moments of the folded angle can still miss a linear combination of site values.

**Frozen population.** Take seven complete rings about each of $180\cdot61$ and $180\cdot67$. Each origin uses the same geometry, separately for all labels and odd labels. Keep the two half-side arcs and residue modulo 30 in centring, so every retained arc-residue sum is zero. On each side form the [original multigraph](lvii_pilot/gln/square.py) with these cells as vertices and the two positions of each equal-$T$ pair as a directed edge. The exact kernel consists of opposite values on each such pair satisfying the cell incidence equations. Thus a basis comes from graph cycles, with one addressed scalar per independent cycle sufficient and necessary to invert an arbitrary centred field linearly. The [calculation](sixty/measured_angles.py) verifies the eighth powers and norm sign on every such pair, builds the centred basis, then uses orthogonal projection $\Pi$ onto this kernel.

Use the actual field $Y=(\log n)[n\text{ prime}]-W(n)$ with $W=15/4$ on units modulo 30 and zero elsewhere. Compare each eight-ordinate wave with its $+.01$ and next-ordinate controls, from [the saved lists](../artifacts/campaign57/wavekey.json). The fixed list uses the first eight ordinates. Reuse the two old scaled lists from 5632 and 6400 respectively without refitting. Each wave $Z$ is the [historical first difference](fiftyseven/waveinside.py) multiplied by $W$. Apply the same centring to all fields. The gain is $(2\langle Y,Z\rangle-\|Z\|^2)/\|Y\|^2$. Its missing part replaces $Y,Z$ by their projections in the numerator only.

| Ring centre | Origin | Cycles per side over 7 rings, all / odd | Hidden prime energy, all / odd | Gain at scaled zeros, all | Missing part, all |
|---:|---:|---:|---:|---:|---:|
| 10,980 | 1 | 4 / 3 | 1099.35 / 999.41 | $7.66\,10^{-9}$ | $-1.02\,10^{-10}$ |
| 10,980 | 2 | 4 / 0 | 99.94 / 0 | $8.03\,10^{-9}$ | $5.66\,10^{-11}$ |
| 12,060 | 1 | 2 / 2 | 271.53 / 271.53 | $6.70\,10^{-8}$ | $-2.35\,10^{-10}$ |
| 12,060 | 2 | 2 / 0 | 0 / 0 | $6.79\,10^{-8}$ | 0 |

Contrary to the forecast for the raw comparison, the scaled zero lists beat **both** controls on both windows at both origins. At origin one and 10,980 the translated and next gains are $-1.57\,10^{-8}$ and $-4.40\,10^{-8}$. At 12,060 they are $5.67\,10^{-8}$ and $9.50\,10^{-9}$. The first eight fixed ordinates fail the same comparison on each window. The angular component hidden at origin one opposes the scaled gain in both windows. The scores are small, the origins are strongly dependent and the bands were selected to carry geometric collisions. The ordering is a result on these paired populations only. It supplies no reliability or global prediction theorem.

**Numerical check.** The historical step computation subtracts large neighbouring cumulative values. On every potentially lost position a second calculation uses $u=n-1/2$, $z=1/2+i\gamma$ and
\[
 -2\Re\left(u^z\,\operatorname{expm1}(z\log(1+1/u))/z\right)
\]
per ordinate, using a short logarithmic increment and extended precision. At the second window and origin one the hidden fixed-list energy was $5.35\,10^{-16}$ by direct subtraction but $5.70\,10^{-16}$ by this calculation. A one-percent agreement expectation fails on that tiny component. At 10,980 the stable full-site values for the fixed list are $4.41\,10^{-13}$ and $8.73\,10^{-14}$ at the two origins. At 12,060 and origin two even the fixed-list residual vanishes. Thus the forecast of a nonzero hidden fixed functional requires an origin restriction. These are numerical projections, with the original calculations and the stable comparisons kept separately in the [archive](../artifacts/campaign60/measured_angles.json).

## The two inherited periods have different derivative orders

The exact reason for selecting these radii gives another transfer, independent of prime statistics. At radius 180 two signed vectors on a side are
\[
 h_1=[-90]-[60]-[-60]+[90],\quad
 h_2=[-90]-[60]-[0]+[180].
\]
The three pairs $(-90,60),(-60,90),(0,180)$ have equal folded angles **within** each pair. The two cycles have every cell sum zero. Scale each offset and the radius by **any** positive integer $k$. The angles do not change and all six offsets remain zero modulo 30. The same cycles survive, retaining the odd-only support at origin one. Every affected site has zero wheel weight and an even composite label at origin two. These two particular periods therefore contribute exactly zero there, although other radii in the window need not share that property.

On these two vectors the matrix of first and second spatial moments is
\[
 \begin{pmatrix}0&30k\\9000k^2&36900k^2\end{pmatrix}.
\]
Thus one linear trend misses $h_1$, and the second moment recovers both over the reals. Their two-column integer map has Smith factors $30k,9000k^2$ by the entry gcd and determinant. This concerns the displayed sublattice even if the full radius has more cycles. The two scalar marks and the earlier addressed chord correction have different integral prices.

The measured derivative consequence can be seen directly. Put $R=180$, $N=4R^2 k^2$ and $\beta_t=(2s-3)R+t$, so $n=N+k\beta_t+1$ at origin one. The exact wave step for one fixed ordinate $\gamma$ is the integral of $-2\Re u^\nu$ over $[n-1/2,n+1/2]$, with $\nu=-1/2+i\gamma$. Let $d$ be 2 for $h_1$ and 1 for $h_2$. Taylor expansion about $N$ and the vanishing lower moments give the signed wave response
\[
 -\frac{15}{2}\Re\!\left[\binom{\nu}{d}N^{\nu-d} k^d
        \sum_t h(t)t^d\right] + O_\gamma(k^{-d-2}) .
\]
The centring terms cancel identically. Hence one residual has a $k^{-3}$ oscillatory leading term and the other a $k^{-2}$ term. Each carries frequency $2\gamma$ in $\log k$ with an explicitly determined complex amplitude. This is a law for a **specified wave** on the inherited signed configurations. It gives a physical recovery test for derivative order and a place to look for oscillations in actual fields. It does not derive such a law for prime labels.

**What returns to the other experiments.** A marked angular mode can restore a component of a field whose contribution to the chosen gain has the wrong sign. A sufficient mask for an incidence dimension can lose the deadline of an operation. And a single ordered mark can survive multiplication at the exact same unit radius where every unmarked layer aggregate vanished. The next test is to acquire the two spatial moments before losing the sign, disclose the origin after one write, and ask which moments remain feasible for both physical alignments.


## Two different prices of taking a limit

**Frequency cost.** The optimal mean sign counts above are finite. If a probe at harmonic $k$ costs $k^\alpha$, the threshold for a finite expected exact bill at orders 4 and 8 is **$\alpha<1$**. For sufficiency, scan in order. Only boundedly many cells remain undecided at each depth, of total measure $O(2^{-d})$ after $d$ signs. For necessity, a non-dyadic answer boundary leaves at least one undecided cell at every depth. An exact procedure must query some higher harmonic on that cell, regardless of earlier ordering. A stopping path using only the lower harmonics would apply throughout the cell. The probability of a maximum harmonic at least $2^d$ is thus at least a constant times $2^{-d}$. Summing the successive costs of crossing these levels diverges already at $\alpha=1$. The smooth derivative lower bound has the same moment threshold, derived there from a near return rather than from the masks.

**Mellin reading on scaled cycles.** At origin one put $F(k)=k^{d+1}\langle h,Z\rangle$ on the scaled offsets. For a finite list of distinct fixed positive ordinates the spatial moment formula gives
\[
 F(k)=\sum_\gamma \Re(C_\gamma k^{2i\gamma})+O(k^{-1})
\]
with explicit nonzero $C_\gamma$ for both cycles. Thus
\[
 \lim_{K\to\infty}\frac1{\log K}\sum_{k\le K}\frac{F(k)}{k^{1+2i\eta}}
    = \tfrac12 C_\eta,\qquad
 \lim_{K\to\infty}\frac1{\log K}\sum_{k\le K}\frac{F(k)^2}{k}
    =\tfrac12\sum_\gamma |C_\gamma|^2
\]
for $\eta>0$, with $C_\eta=0$ off the list. This follows by comparing $\sum_{k\le K}k^{-1+it}$ to its integral, whose error is bounded at each fixed $t$ by the integrable derivative. The first limit returns the supplied frequencies and phases. The second proves that the leading residual really persists in logarithmic mean. At origin two the inherited cycles have zero wheel response throughout.

With only $k=q^j$ a normalized complex leading mode aliases frequencies separated by $\pi/\log q$. Taking both the powers of two and powers of three does not resolve every finite mixture of **unknown** amplitudes. Write $a=\pi/\log2$, $b=\pi/\log3$. Equal unit leading coefficients on $\{\eta,\eta+a+b\}$ and on $\{\eta+a,\eta+b\}$ give identical leading signals on each separate schedule. The mixed schedule $k=2^i3^j$ restores the pairing by the two-variable character average. Its frequency pairs are distinct since $\log2/\log3$ is irrational. The lower-order errors disappear in the average over growing rectangles. This is a return from angular periods to the common-frequency and shared-clock problem. It concerns a specified family of linear signals, with no assumption that the integer labels themselves are generated by such a finite sum.
