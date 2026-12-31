# Moving centres, mixed products and two order deadlines

[Forecast](fiftynine/spirallimits.md) · [Calculations](fiftynine/spirallimits.py) · [Records](../artifacts/campaign59/spirallimits.json) · [Tests](../test_composition59_spirallimits.py) · [Context protocol](context/README.md)

## A width bound without bounded offsets

Keep [the LVIII four-arm contract](campaign58_horizons.md#nonuniform-growth-at-the-interlaced-clock). In each column of the four equal raw arms use a unanimous or balanced pattern. Flip the unanimous columns. Repeat date $i$ a common width $w_i$ on each arm before alternating the signs and inserting the clock. Write $L$ for the raw length across all arms, $M=L\mu$ for its stretched length, $m=\min w_i$. Require the same ordinary powers on the stretched signs and equal counts through $e+1$ outer letters. Assume $m\to\infty$, $2m\le e<3m$ and $3m-e\to\infty$. Neither the raw arm length nor **any upper bound on the widths** is prescribed. Then both limiting suprema at $2e+2$ and $2e+1$ retain exactly the [LVII values](campaign57_armlimits.md#two-metrics-and-both-parities), in both metrics.

Use $p$ for the fraction of changes in the raw word. Let $A_r$ count neighboring pairs of change gaps summing to $r$. Use the metric's limiting parameter for $\alpha,K,\delta,\theta=-\alpha^{-2}$ from [the normalized trace](campaign57_armlimits.md#trace-calculation-for-every-fixed-carrier), and set
\[
 q=\frac1L\left|\sum_{e\le r<3m}\theta^{r-e}\Delta A_r\right|,
 \qquad x=\frac e{2\mu}.
\]
The uniform slope expansion there and [its length-uniform remainder](campaign58_horizons.md#a-uniform-logarithmic-expansion) require only $g_i\ge m$ on each gap. Equality of powers identifies $A_r-B_r$ for $r<3m$ where $B_r$ counts single gaps of width $r$. Equality of windows separates the two through $r<e$. Thus the difference in log spectral radius is
\[
       -\delta^2\theta^e\sum_{e\le r<3m}\theta^{r-e}\Delta A_r
                    +O(L|\theta|^{3m}).
\]
Below $3m$ any contributing pair spans exactly two raw widths. The four-arm calculation bounds the absolute contribution of each starting phase by one and charges two changes at its middle transition. Hence $q\le p/2$. This alone can be loose when $x>1$.

**Charge actual widths as well.** Let $N$ be the number of phases with nonzero contribution in the indicated range. Each uses two adjacent widths in an arm whose sum is at least $e$. Each width occurs at most twice, counting cyclic occurrences. The total width of one arm is $M/4$. Thus
\[
                eN\le 2M/4,\qquad xq\le xN/L\le1/4 .
\]
This handles any concentration of long widths on the contributing phases, including phases straddling a seam.

For the plane the normalized leading value is $L_{\rm plane}(xp,xq)$ in [the earlier notation](campaign57_armlimits.md#two-metrics-and-both-parities). Indeed the pressure is divided by $2M\log(3/2)$ and the window multiplier contains $2e+2$. For the address zero $z_a^7\alpha(z_a)=1$ write $\beta=d\log\alpha/d\log z$, $D=7+\beta$. At a finite zero
\[
        \log z_m-\log z_a=-p\log K/(\mu D)+O(\mu^{-2}+\mu^{-1}|\theta|^m).
\]
The error includes the exponentially small per-gap correction since $\mu^{-1}|\theta|^m$ need not be $O(\mu^{-2})$ for arbitrary $\mu$. Multiplication by $e=O(m)$ still sends this remainder to zero. Consequently the address multiplier from the shifted zero is $K^{4xp\beta/D}$. Replacing $\theta^{r-e}$ by its limiting value inside the sum is uniform after division by $L$, since the logarithmic derivative is bounded by a constant times $(r-e)|\theta|^{r-e}$ locally. The normalized third-order remainder tends to zero by $3m-e\to\infty$. Thus the address value is $L_{\rm address}(xp,xq)+o(1)$ as well.

For $xp\le1/2$ use $xq\le xp/2$ and monotonicity of $tK^{4t\beta/D}$ through $1/2$. Above $1/2$ use $xq\le1/4$ and the nonpositive address exponent. The plane multiplier is constant in $p$. This gives the old even supremum $L_*=L(1/2,1/4)$, and $L_*/\alpha$ one window earlier. The two-width constructions still approach both bounds. This result is for the prescribed interlaced family. The sign of the physical pair can change with parity.

## A single record through fourteen

At the trial dimension one average log pressure over compass angle on a **single** complete sign record. Compare balanced cyclic words of a fixed even length modulo translation and overall sign. Require agreement of all cyclic correlations on the signs and on their consecutive pair products. This includes every candidate for the stronger [mixture experiment](campaign58_horizons.md#beyond-the-tenth-compass-mean). Each nontrivial pair at lengths ten, twelve and fourteen is a reversal. All are already separated by their **tenth** mean.

| Length | Pairs in the test | Nonzero tenth differences | First pair | Difference mod 100003 |
|---:|---:|---:|---|---:|
|10|2|2|55,59|54571|
|12|9|9|111,123|67095|
|14|43|43|223,251|42441|

Use the [balanced representative enumeration](fiftyseven/doublepower.py) and the [cyclic coefficient recursion](fiftyfive/_moments.py). At degree $k$ keep Fourier powers $h$ with $|h|\le10-k$. A power outside cannot return to zero in the remaining degree. The nonlinear product terms obey the same rule by $|h|\le k$ at each degree. Work in residues modulo 100003. All factorial, radial, log and geometric divisors used are units by the inversion checks. For zero spatial mode and positive radial order $r$, transfer each forcing at every site to the next $j=1,\ldots,n$ sites with factor $2^{(n+1-j)r}/(2^{nr}-1)$. The other modes move by successive halving. Logarithms use formal division before summing over the period. The two earlier exact rational values reduce to the new residues. All reported residues are nonzero, proving separation in characteristic zero. The [earlier lower-degree agreement](campaign57_tenth.md) and equality of squared triple sums on reversal then give separation of the implicit dimension coefficient too. The twelfth-degree cancellation in a **distribution** of complete words is unaffected.

### A short distinction using cross lengths

Let $T_{ij}$ be the product of $j$ consecutive signs from position $i$, starting with $T_{i0}=1$. Measure $\sum_i T_{ij}T_{i+t,k}$. Reversing the record preserves every autocorrelation $j=k$, even for products spanning many periods. At ten, minimizing first by largest length, then other length, then lag with $j\le k$, the first distinction has $(j,k)=(1,2)$ at lag three for 55/59 or two for 91/109. This measurement requires a choice of sign. With global sign hidden restrict to $j+k$ even. Both split at **$(1,3,2)$**, giving $(-6,2)$ and $(6,-2)$ respectively. The balanced nonzero unequal mixture multiplicities in LVIII still leave this splitting statistic unequal. One can ask a marked lower-degree question in place of waiting for a high-order coefficient if the new reading is permitted.

There is an all-length sufficient condition. Suppose $T$ on $j=0,\ldots,n-1$ is invertible. Give all **signed** mixed measurements at lags zero and one and the final constant product of length $n$. With cyclic shift $S$, equality of $T^\top T$ and $T^\top ST$ identifies $T'=PT$ with $P$ orthogonal and $PS=SP$. Also $P\mathbf1=\mathbf1$. With $D$ diagonal in the sign word, $DST$ is $T$ shifted one column, appending the known constant. Thus $PD=D'P$. Any nonzero cyclic diagonal of the circulant $P$ identifies a translation of the sign word. This argument does not reconstruct singular $T$ or promise the same inverse when only even total length is retained.

### All lengths, including singular product tables

Buy **all** mixed lengths and lags, signed as above. Write $a_0=1$, $a_{i+1}=x_i a_i$ for the prefix of a cyclic sign record $x$. Its period divides $n$ when the final product is positive and $2n$ otherwise.

**For every record length, this menu and the final product recover the sign record up to translation.** Missing frequencies can make the product table singular. For instance $a=(1,1,1,-1,-1,-1,1,-1)$ has mean zero and period eight. Its sign word $(+,+,-,+,+,-,-,-)$ is balanced. The eight product columns sum to zero. The result below still applies. It is an identification statement for this instrument. No claim of literature priority is intended.

#### Four-point data

The readings become
\[
                    \sum_i a_i a_{i+j} a_{i+t} a_{i+t+k}.
\]
The known final product supplies any index shift by $n$ and the summand repeats after $n$. Thus the readings with lengths and lags from zero to $n-1$ give every four-point correlation, scaled to the period. Ordinary correlations are included by duplicating an index. They determine the Fourier support, magnitudes and least period $m$, so possible competitors can be compared on the same cyclic group.

Let $S\subset\mathbf Z/m$ be that support. For two records with the same readings let $r(s)$ be the unit complex ratio of the second prefix coefficient to the first at $s\in S$. Fourier transforming in three offsets gives products of the four coefficients at frequencies summing to zero. This follows by expanding the four factors and summing over the base point. Reality turns negative frequencies into conjugates. Consequently
\[
                r(b)/r(a)=r(d)/r(c)
                \qquad(a,b,c,d\in S,\ b-a=d-c).
\]
Call this common ratio $R(b-a)$.

Resolve the cyclic group into its prime-power axes. On every $p^e$ axis the support must include a point whose coordinate is a unit. Otherwise the period divides $m/p$. At any fixed complementary frequency where one unit occurs, **all** units occur, by conjugacy of primitive roots and the Chinese remainder theorem. Indeed one can multiply the frequency by a unit equal to one on the other axes.

We will also use reduction modulo $p$ **on the complementary group** of order $N=m/p^e$. One can reduce integral $N$th-root sums modulo a prime above $p$ in $\mathbf Z[\zeta_N]$. The Fourier matrix there remains invertible, since the usual inverse requires only division by $N$. A nonzero reduced coefficient in particular was nonzero over the complex numbers.

#### Single-axis changes

For each odd $p$, every increment $h$ on that axis alone is a difference of two units in a fixed fibre of $S$. To prove $R(h+k)=R(h)R(k)$ take three units $u,u+h,u+h+k$ in that fibre. One need only avoid $0,-h,-h-k$ modulo $p$. This works unless $p=3$ and $h,k$ have the same nonzero residue modulo three.

**At three a mixed triple of signs forces the missing frequency.** In physical coordinates $(x,y)$ for the $3^e$ axis and its complement put
\[
       B(x,y)=\sum_{j=0}^2 a(x+j3^{e-1},y),\qquad C=3a-B .
\]
Some such triple is mixed since the period is $m$, so at some fixed $x$ the row $B(x,\cdot)$ is nonzero modulo three. On this row $C\equiv-B$. Fourier transformation in $y$ modulo three now supplies the **same** complementary frequency at which both partial transforms are nonzero. Return to characteristic zero. Invertibility in $x$ gives a full frequency from each. The spectrum of $B$ is precisely the part of $S$ divisible by three on the specified axis, and that of $C$ is its unit part. Thus in one fibre we have three endpoints with residues $0,1,2$. Taking these in either direction supplies both exceptional sums. Every other pair of increments in those residues differs by multiples of three, along which the law already holds. This proves that $R$ on each odd axis is a character.

At $p=2$, the odd coordinates in a fibre give all **even** increments and all triples for such increments. This gives a character on the even subgroup. Extend it to the full axis and divide the ratios by this extension. Ratios in a fibre now agree within each parity. If a fibre has both parities, fix its even endpoint. Every odd increment can be taken from this point to an odd one and also from an odd point to it. The normalized ratio for odd increments is therefore a common sign. If needed, use the other extension, differing by the parity character. This makes ratios agree throughout every fibre. The same conclusion holds when there is no mixed fibre.

#### Why independent signs cannot remain

Remove the product of the single-axis characters by shifting the second prefix. The remaining ratio agrees between any two supported frequencies differing in one coordinate. In particular it agrees at $s$ and $-s$, by negating one coordinate at a time using conjugacy. Reality makes it a sign. Moreover, at a given frequency of the **entire odd part** the sign is independent of the two-power coordinate.

Let $a'$ be the shifted competitor. Form $P=(a+a')/2$ and $Q=(a-a')/2$. Both take values $0,\pm1$. Their spectra project to **disjoint sets on the odd part**, since a common projection would require two different signs there. Fix a physical coordinate of the two-power part, possibly trivial. On this slice the transforms of $P,Q$ on the odd part still have disjoint support, by Fourier inversion in the fixed coordinate. But $P+Q=a\equiv1\bmod2$. Reduce on the odd part modulo two. At every nonzero frequency the two transforms sum to zero and one was already zero. Thus both vanish there. Inverting, each slice of $P$ has constant parity, so is either identically zero or entirely signs. The same holds for $Q$.

Every nonempty slice therefore has nonzero sum in characteristic zero, since its size is odd. If both $P,Q$ were nonzero they would share the zero frequency of the odd part, a contradiction. Hence $a'=\pm a$. Passing to adjacent products removes this last sign and proves recovery.

#### A connected support and an explicit inverse

The proof gives more than uniqueness. Join two supported frequencies when they differ on just one prime-power axis. **This graph is connected for every periodic sign sequence.** To see it, project the sequence onto each connected component of frequencies. Each component is closed under conjugacy since one can change the unit on one axis at a time. For every $p^e\parallel m$ one can perform the same projection using just the complementary group of order $N=m/p^e$. Indeed every supported point over the same complementary frequency belongs to the same component. The projection kernel has denominator dividing $N$ since its numerator is a conjugacy-invariant sum of roots of unity and hence an integer. The greatest common divisor of those denominators over all $p$ is one, so each component gives an integer sequence.

The component sequences add to $a$ and their squared norms sum to $m$ by orthogonality. At each position at least one summand must be a nonzero integer. Equality forces exactly one $\pm1$ there. Now use the projection on the odd part alone, which has odd denominator. Modulo two the input is constant, so each projection missing frequency zero on that odd part vanishes modulo two everywhere, hence vanishes integrally. Only one component can include that projection of zero. This proves connectivity, also immediate at period one.

For an explicit inverse let $g(s)$ be the unknown unit phase at frequency $s$. For each pure-axis displacement $h$ with $E_h=\{s:s,s+h\in S\}$ nonempty the four-point data give the rank-one Gram matrix of
\[
               q_h(s)=g(s+h)/g(s),\qquad s,s+h\in S ,
\]
by division by the known positive magnitudes. Read a column to write $q_h=c_h b_h$ with $b_h$ known and one unknown unit $c_h$. Set $q_0=1$. At any admissible triple,
\[
                c_{h+k}=c_hc_k\, b_h(s)b_k(s+h)/b_{h+k}(s).
\]
On an odd axis of size $D$ advance repeatedly by one. Every required triple exists. Even at three, in the exceptional case take the multiple-of-three endpoint $s$ just proved available. Both $s+h$ and $s+h+k$ are then units in that fibre. Returning to zero determines $c_1^D$. Any root works, since changing it realizes a cyclic shift. On a two-power axis first repeat by steps of two inside the odd fibre. If both parities occur in one fibre, the triple odd, even, odd gives $c_1^2$ from $c_2$. At $D=2$ this repeats the odd endpoint with $c_2=c_0=1$. Taking either root again changes only the shift. All other odd increments then follow by adding an even increment after a step from an even endpoint to an odd one. If no mixed fibre exists, every odd $E_h$ on this axis is empty and is skipped.

Recover the phases up to one global constant by multiplying these ratios along a spanning tree. After Fourier inversion normalize the first entry to one and take neighboring products. This gives a finite exact construction using complex arithmetic and root choices. It does not bound the sensitivity when a nonzero magnitude is tiny. The [literal checks](../test_composition59_spirallimits.py) compare signed readings of all cyclic sign words through nine and the odd hidden-sign reduction. The inverse and the even hidden-sign criteria below are proved separately.

**Return to the hidden-sign experiment.** At odd length take only $j,k\in\{0,2,4,\ldots,n-1\}$. Normalize each word by its one global sign making the final product positive. In this representative the product on any nonempty interval equals that on its complement. Replace each odd interval by its complement, advancing its start by the old length and updating the relative lag modulo $n$. Each new length is even, still below $n$, and the product is unchanged. Equivalently one could extend one length by a whole period to correct total parity, as in the direct checks. Every signed reading used in the proof is therefore available on the normalized word. This recovers the orbit under sign and shift. With the final product known in the calibrated version at any $n$, the same complement rule with that known sign suffices using lengths through $\lfloor n/2\rfloor$.

#### Paying for mixed observations

The full table can be read with **two rounds and at most $O(n^2\tau(n))$ scalar readings**, where $\tau(n)$ is the number of divisors. Use the $L=\lfloor n/2\rfloor+1$ lengths from the calibrated complement rule or the $L=(n+1)/2$ even lengths from the odd hidden-sign rule. Charge the final product separately when needed.

1. Buy all $nL$ autocorrelations on these lengths. Fourier transformation in the lag gives every column's squared magnitudes. At each frequency the lag transforms of the mixed table are a rank-one Gram matrix on lengths, or zero. The diagonal is now known.
2. Select pivot lengths meeting every active frequency. If a length serves one frequency it serves all others of that order by conjugacy, because the column consists of integer signs. Thus $a\le\tau(n)$ distinct pivots suffice. For every unordered pair of lengths with at least one pivot buy all lags unless already known. This costs $n[a(L-a)+\binom a2]$. Opposite order reverses the lag. At each frequency divide the outer product of a known nonzero pivot column and its adjoint by the pivot diagonal. This restores all entries.

This is a physical post-disclosure purchase of literal comparisons. It does not substitute a weighted sum for many paid measurements. Given nonnegative per-pivot fees the corresponding second-round selection is precisely coverage of the active *orders*, with no need for one column per distinct frequency. If one wants $r$ spare pivot lengths at each order, require $r+1$ different covering columns there. That last guarantee concerns destruction of entire **pivots** while retaining the diagonal data and the other requested columns.

#### Even length without a sign mark

For even $n$ keep only the mixed readings of two **even** lengths and the final product, itself invariant. In a reading with both lengths odd the four offsets $0,j,t,t+k$ have two even and two odd members. Pair like parities and shift to start at zero. This uses two even lengths and the final-product sign for any wrap. We therefore have all readings of even total length. The two-round pivot rule above applies equally to the restricted list.

Index the possibly nonzero prefix coefficients by $A_j$ on $j\bmod n$. Use frequency $j$ on length $n$ for positive final product, frequency $2j+1$ on length $2n$ otherwise. Negating the word multiplies the prefix by $(-1)^i$, so in either convention it shifts $j$ by $m_0=n/2$. Zeroing the missing four-point values in the spatial table gives precisely the average between the original and this shifted table. The parity condition on the four offsets is $j+k$ even in the original product readings.

Put $p_j=|A_j|^2$. The known averages of the ordinary and fourth correlations give $p_j+p_{j+m_0}$ and $p_jp_k+p_{j+m_0}p_{k+m_0}$, removing the common factor of one half. Subtract the product of sums from twice the second array. The rank-one matrix of the differences $p_j-p_{j+m_0}$ results. Thus the power vector is determined up to the allowed common swap.

For lag $h$ put $W_j=A_{j+h}\overline{A_j}$. The available matrix is
\[
               G_{jk}=W_j\overline W_k+W_{j+m_0}\overline W_{k+m_0}.
\]
If some $j$ has $W_j\ne0$ but $W_{j+m_0}=0$, that column recovers all of $W$ up to a common phase.

* **One missing frequency.** Suppose the final product is positive, $n\ge6$ and exactly one coefficient is missing. By reality and a possible swap take the missing coefficient to be zero-frequency. At both $h=1,2$ use $j=m_0$ in the preceding column test. For a competitor, the first lag now implies $A'_j/A_j=c\lambda^j$ for $j=1,\ldots,n-1$. The second lag compares $1\to3$ with $n-1\to1$, forcing $\lambda^2=\lambda^{2-n}$. Thus $\lambda$ is a shift, and the remaining constant disappears from the sign record. The singular eight-site example above applies. Its even non-DC coefficients are $4$ and $-2\pm2i$ without scaling. Its exact period forces the primitive coefficients to be present as well.
* **A test at full support.** Use $h=1$. The arrays $G_{jk}\pm G_{j,k+m_0}$ give the separate rank-one Gram matrices of $W_j\pm W_{j+m_0}$. Choose representatives $U,V$ of these two vectors. A zero vector leaves just one phase to set. Otherwise the relative phase $\lambda$ must satisfy
\[
   \operatorname{Re}(\lambda U_j\overline V_j)=p_jp_{j+1}-p_{j+m_0}p_{j+1+m_0}.
\]
If these real equations have rank two, they determine that phase uniquely. Now $W$ is known up to one common phase. All its entries are nonzero. Taking phase ratios around the cycle forces any competitor's increment to be an $n$th root of unity, again just translation. In the antiperiodic convention translation also contributes a common phase, canceled by normalizing the prefix.

At rank one, the real line meets the unit circle at most twice. For each candidate fix the common phase of $W$ using $\prod_j W_j=\prod_j p_j$. The $n$ choices are related by translation. Recover the $A_j$ by consecutive ratios, normalize the prefix, and verify signs and all the observed entries. Thus at rank one **at most two orbits** are possible. If $p_j=p_{j+m_0}$ everywhere, the two phase choices are antipodal, exchanging $W$ with its half-shift. With the powers unchanged this is exactly the allowed sign ambiguity.

#### Why rank zero gives no extra ambiguity

The following argument from the digit comparison completes the **two-orbit bound on every full-support record**, including antiperiodic indexing. Write $d=n/2$ and $z_j=A_{j+d}/A_j$. At rank zero each $U_j\overline V_j$ vanishes. Hence $W_{j+d}=s_jW_j$ with a known $s_j=\pm1$ according to which component vanishes. Then
\[
                z_{j+1}\overline z_j=s_j,\qquad z_{j+d}=1/z_j .
\]
The moduli alternate $u,1/u$. The phases agree up to signs.

**Positive product and even $d$.** The inversion identity forces $u=1$, and $z_0$ is real. Hence $z_j=\pm1$ are all known up to a common minus, realized by one translation. The two physical subsequences $E_t=a_{2t}$ and $O_t=a_{2t+1}$ of length $d$ have disjoint spectra partitioning $\mathbf Z/d$, since $A_j=\widehat E_j+e^{-2\pi i j/n}\widehat O_j$ and the half-shift negates only the second term.

All-even offsets give the sum of the four-point correlations of $E,O$. The disjoint spectra separate them by Fourier transformation. Each subsequence is thus known up to its own shift and sign by the signed proof applied to periodic prefixes. Two even and two odd offsets give the mixed four-point correlations with two $E$ and two $O$ entries. The term starting on the other parity has the roles exchanged, with known shifts by one, and again the spectra separate them. Let $D_E,D_O$ be the two support difference sets. A relative shift must annihilate their intersection, since every common difference gives a nonzero product of two coefficient pairs with opposite total frequencies. The larger support has every difference if strictly larger. At equality the two difference sets agree, since complementary subsets of equal size have identical ordinary autocorrelations. Hence the relative shift annihilates the smaller difference set. It acts on the smaller subsequence by just a constant sign. The independent signs are allowed by an overall prefix sign and the modulation $(-1)^i$. This proves uniqueness.

**Positive product and odd $d$.** Form the two length-$d$ arrays
\[
                B_t=(a_t+a_{t+d})/2,\qquad C_t=(-1)^t(a_t-a_{t+d})/2.
\]
They partition the positions into two nonempty supports with values $\pm1$ there. Their Fourier coefficients are $A_{2j}/2,A_{2j+d}/2$. Their ratios are $\pm u$, with $u=|z_0|$ rational. The corresponding sign multiplier is Galois-invariant, so the spatial operator $T$ has entries in $(1/d)\mathbf Z$. Since $C=uTB$ and $B=u^{-1}TC$, both $du$ and $d/u$ are integers. The reduced numerator and denominator of $u$ are odd. Parseval would make the two support sizes have ratio $u^2$, impossible when their sum $d$ is odd. This case cannot occur.

**Negative product.** Conjugacy now reverses the parity of $j$, forcing $u=1$. The two identities give either all $z_j=\pm1$ or all $z_j=\pm i$. In the real case the even and odd subsequences, now antiperiodic of half-period $d$, again have disjoint support. Yet both must contain the same primitive two-power frequencies on the length-$2d$ group. Averaging over the odd part gives nonzero sums of odd numbers of signs, leaving at least one such frequency since antiperiodicity permits only odd indices. Conjugacy then gives all of them. This excludes the real case.

In the imaginary case the unit $1+n$ acting on frequencies modulo $2n$ interchanges $A_j$ with $A_{j+d}$. If $d$ is even it fixes $i$, contradicting inversion of $z_j$. Thus $d$ is odd. Write $q_j=e^{-\pi i(2j+1)/n}$. The even and odd subsequence transforms at the odd frequencies of order dividing $2d$ satisfy
\[
   A_j=\widehat E_j+q_j\widehat O_j,\qquad
   \widehat O_j/\widehat E_j=\pm i q_j^{-1}=\pm q_j^{d-1}.
\]
Remove the shift $(d-1)/2$ on the subsequence. Multiplying both physical subsequences by $(-1)^t$ now gives period $d$, and their Fourier ratios are signs. The odd-part reduction modulo two above forces one global sign. Undoing the shifts gives $z_j=\pm i(-1)^j$ with one fixed choice of sign. Consequently every $s_j=-1$, so $U=0$, a case already settled. This finishes the rank-zero analysis. It remains to decide whether two distinct orbits ever occur at rank one, and to classify general sparse supports.

## A second switch harmonic

Keep [the marked consecutive departures](campaign56_powerfibres.md). With $z=(1+i\sqrt{15})/4$ use the same physical marks and substitute $z^j$ for $z$ in the complex fractional response. This multiplies the angular frequency by $j$ and keeps the geometric coordinates. The primitive polynomial is
\[
        H_j(T)=2^j T^2-u_j T+2^j,\qquad
        u_0=2,\quad u_1=1,\quad u_j=u_{j-1}-4u_{j-2}.
\]
Indeed $u_j=(2z)^j+(2\bar z)^j$ is odd for $j>0$. The root is nonreal and no two positive frequencies give the same conjugate pair, as $z$ has infinite order. Equality at a power first requires equality of a rational and a $\sqrt{15}$ component separately. The nonreflected alternative forces identical schedules, since a nonzero difference polynomial with coefficients in $\{-1,0,1\}$ cannot have a primitive divisor of leading coefficient $2^j$. A distinct pair at $k$ switches must therefore satisfy
\[
    \prod_{j\in J}H_j(T)\ \bigm|\ \sum_{i=0}^{k-1}(k-d_i)T^i,\qquad
                        d_i=y_i+x_{k-1-i}-1.
\]
Here $J$ is the set of measured harmonics. The individual reflection equations are the [same telescoping identity](campaign56_powerfibres.md#reflection-in-the-complex-field) at $z^j$. Distinct primitive irreducible divisors combine integrally. Thus $k\equiv0,\pm1\bmod 2^{\sum_{j\in J}j}$. In particular successive frequencies with $\sum j>\log_2(k+1)$ always suffice for $k>1$.

For any single $j\ge2$ an ambiguity has **zero density in length**. Put $B=2^j$. For any $r\le k$ and proposed $r$ initial digits $d_i$, at most one class of $k$ modulo $B^r$ can give integral quotient coefficients. For two length choices differing by $h$, the difference coefficients start at $h/B$ and satisfy $B c_i=h+u_j c_{i-1}-B c_{i-2}$ with $c_{-1}=0$. Their 2-adic valuations are $v_2(h)-(i+1)j$ by the unique least term, since $u_j$ is odd. Hence $B^r\mid h$. There are at most $3^r$ strings. With $r=\lfloor\log_B K\rfloor$, the number of potentially ambiguous lengths up to $K$ is $O_j(K^{\log_B3})$, including the few shorter than $r$.

For each fixed $k$, the quotient recurrence is deterministic when its divisor has constant coefficient at least four. Subtract previous contributions and choose the unique $d_i\in\{-1,0,1\}$ allowing integral division, if any. At termination require the final $\deg H$ coefficients of the computed quotient to be zero. For $H_2=(4,7,4)$ the only surviving lengths through **16,384** are 1 and 60. For $H_1H_2=(8,10,9,10,8)$ only 1 survives, a diagonal solution. Thus two powers distinguish every schedule on the whole tested interval, including length 181. This is a finite conclusion that goes beyond the immediate congruence exclusion.

### Two higher frequencies recover every length

**Any two distinct integral frequencies at least two suffice**, even without the original frequency. The two angular readings can be fixed in advance, for example 2 and 3. This changes neither the physical marks nor the switch dates. The same proof permits frequencies 1 and 2 at every even length.

Suppose two distinct schedules have the same powers. Write $D$ for the reflected polynomial on the right above. The length-one case with distinct schedules has $d_0=0$ and $D=1$. At $k>1$ a constant digit sequence is impossible because no power of $z$ is a root of unity and $k-d_0\ne0$. Let $i>0$ be the first change in $d$, put $\Delta=d_i-d_0$ and $n=v_2(k-d_0)$. For any measured $j$ the integral polynomial
\[
        C=(1-T)D/H_j
\]
has $c_0=(k-d_0)/2^j$. With $c_{-1}=0$, the recurrence $2^j c_r=u_jc_{r-1}-2^j c_{r-2}$ gives
\[
         v_2(c_r)=n-(r+1)j,\qquad 0\le r<i ,
\]
since the first summand has strictly smaller valuation. At $i$ there is one more summand $-\Delta$. Whenever $v_2(\Delta)<j$, divisibility by $2^j$ forces
\[
                    n=ij+v_2(\Delta).
\]
Only **one** frequency can meet this equality. Here $v_2(\Delta)\le1$, and at even $k$ divisibility forces $d_0=0$ so $v_2(\Delta)=0$. This proves the claims. The argument for 1 and 2 leaves the odd case in which the first change is from one extreme digit straight to the other.

### How much precision?

The [second-frequency survivor](../artifacts/campaign59/spiralorders.json) at sixty is genuine. The deterministic quotient gives the digit word $(0,-1,1,-1,1,0,0,1,-1,1,-1,0)$ repeated five times. Each of twenty zeroes gives two assignments. The word is palindromic, so for a fixed point of the reflection these choices are free on only ten mirrored pairs. The exact number of unordered distinct collisions is
\[
                  (2^{20}-2^{10})/2=523{,}776 .
\]
The [integer calculation](fiftynine/spiralorders.py) checks the second power tie of schedules 185818850559345300 and 789730114877217525, and the first power split, directly in the two coordinates of $\mathbf Q(\sqrt{15})$.

A precision estimate from the angular work applies to 2 and 3. Use unnormalized $W=2\sum_{s=0}^k g_s z^{js}$ with Gaussian integer coefficients as in the marked formula. For $r\ge0$ one has $(2z)^r=(u_r+i\sqrt{15}v_r)/2$ for integers by the recurrence above with $v_0=0,v_1=1$. Pair opposite lags. Each positive lag contributes $8\operatorname{Re}(g_s\overline{g_t} z^{j(s-t)})$, so $2^{jk-2}|W|^2$ belongs to $\mathbf Z[\sqrt{15}]$ for $jk\ge2$. The conjugate power is the same schedule at inverted phase, hence also in $[0,\ell^2]$ for the [physical length](campaign55_ulamsigns.md#the-path-its-marks-and-its-clocks) $\ell=k(8+2\sqrt2)$. A nonzero power difference times its conjugate has absolute value at least $2^{4-2jk}$. Thus the normalized pair of readings separates any two words in maximum norm by at least
\[
                            2^{4-6k}/\ell^4.
\]
This gives a sufficient $6k+O(\log k)$ fractional bits per power with interval error less than half that gap. It gives no matching precision lower bound or efficient search for the record.

## Who receives the first coordinate?

For the [92-site joint table](campaign57_aheadsplit.md) use the original conflicts from the entire earlier-centre lists. Keep the 1,430 installed joint messages. A fine message determines one of those joint messages and, for either coordinate requested after transmission, must identify the corresponding destination as soon as the reader has just that centre. The sender knows the two destinations, neither centre nor the order of the requests.

With the first coordinate announced in advance, the refinement costs [1,667 or 1,668](campaign58_preview.md#exact-refinements-of-the-physical-table-in-either-order). With either order to be accepted, the exact cost is **1,900**. For each of the 1,430 fixed classes use the graph on its words with conflict if either coordinate conflicts on the physical board. A proper colour class supplies both separate decisions because each of its projections is independent. A monochrome edge would make one decision impossible. The computation matches an explicit clique with a partition in every class requiring a split, on all 8,464 words. For example class 1383 needs at least four parts by its first four words, even though its separate projections can use smaller counts. The [archive](../artifacts/campaign59/spirallimits.json) gives the full histogram and extra cliques. This is a refinement cost. Without preserving the table, sending both scalar labels costs only $38^2=1,444$. The known-order immediate answer is 1,437 and the unrestricted single-joint-table optimum is still open.

A twofold occurrence of one pair type illustrates the role of deadlines. Two classes have projections of price two each but common price four. Repeating two copied two-name announcements is enough there, and no coding of the pair at three names works when either answer comes first. The analogous question with the two coordinate centres given simultaneously uses the weaker joint edge test.

The timing of a single orientation bit has three distinct prices on this table.

* If both agents know the order before interpreting **any** name they can use the two separate codes, at worst 1,668.
* If each fine name must still imply a unique joint message independent of order, but the order is known before choosing its local refinement, the exact price is **1,866**. For each joint message reserve the larger of its two projection costs, reusing local indices across the two promised orders. Necessity follows by fixing that message before exposing the order. The histogram has seven classes saving two relative to the fully hidden case and twenty saving one. If the order can be disclosed on just $b$ joint classes, take these savings in decreasing order.
* With the order unknown until the refinement has been sent the 1,900 computation applies. Alternatively, let $b$ joint classes defer both answers entirely. There are 6, 35, 38 and 265 classes saving respectively 4, 3, 2 and 1 by such a waiver. Subtract the largest $b$ savings. It takes 106 waivers to reach the worse separate bill 1,668, and 337 to reach 1,437.

### A stronger area deficit at the centre

Keep the [hexagon convention and notation](campaign57_hexrange.md#an-area-and-boundary-inequality) in the zero-sum plane. A menu of area at most $6+\epsilon$, $0\le\epsilon\le .01$, serves centre set $S$ by containing $S+H$. Write $A=|S|$, $a=A-\epsilon$, $B$ for the served boundary length, $W\ge V$ the two largest widths and $p$ the third projection measure. The general bound $6a+B\le4$ holds. If the centre belongs to $S$, the stronger bound is
\[
                          6a+B\le4-3/40.
\]
Here is the sharpening.

* When $V\ge1$ the previous argument gives $B\le2W-1$ and $p\le2-W-a$. Set $a_*=(5-2W)/6$, $p_*=(7-4W)/6$, $d=1/80$. If $a\ge a_*-d$ then $0\le p\le p_*+d$. The increasing bound $A\le Wp-p^2/4$ would imply
\[
        0\ge \frac{112W^2-272W+169}{144}
               -d(1+W-p_*/2)+d^2/4.
\]
The right hand side is positive by its negative discriminant and positive leading coefficient.
* When $W<1$ there is no boundary contact. The earlier $6a+W\le4$ suffices for $W\ge3/40$ and $A\le W^2$ suffices below that.
* When $W\ge1>V$, a central menu touches at most one side, with $B\le V$. Use $a\le1/2$ if $V\le37/40$. Otherwise the contrary assumption gives $a\ge a_0=(4-3/40-V)/6$, whence $W+p\le L=3-V-a_0$. Then $p\le L-1$ and $A\le Lp-5p^2/4\le L(L-1)-5(L-1)^2/4$. The last quantity is strictly below $a_0$. Indeed with $u=L-1\in[41/80,23/40]$ it is $u-u^2/4$, whose derivative in $V$ is below $-1/6$ throughout. Already at $37/40$ it is less than $1/2$.

Thus six full-translate menus need area increment at least **$1/480$** since summing the six inequalities charges $36\epsilon$ against at least $3/40$. Apply [the grid rounding and nearest-centre contraction](campaign58_preview.md#the-hexagon-with-a-small-increase-in-area). For every integer $h\ge3841$, $288/h+96/h^2<3/40$. Seven menus are therefore necessary and sufficient on that entire range, improving the earlier threshold 5,761. These are whole translates, a stronger requirement than answering one walk.

### When the orientation bit is also due before reading

Keep [the 18 and 21 step thresholds](campaign58_preview.md#an-index-with-losses-at-18-and-21-steps). Eighteen needs three menus at 75, with 74 sufficient per menu. Twenty-one needs four at 108 or 109, and three at 110 even with the two modes initially hidden. Recover the exact menu index **and** an independent binary orientation flag before using a site. Every combination is allowed. At distance $d=1+a+2b$ for $a$ reported losses and $b$ wrong bits in the message, the exact binary prices are
\[
    n_6(d)=\left\lceil\frac{15d+6[d\ {\rm odd}]}9\right\rceil,\qquad
    n_8(d)=\left\lceil\frac{28d+12[d\ {\rm odd}]}{16}\right\rceil .
\]
In each column at most $M^2/4$ of the $\binom M2$ pairs differ. When $d$ is odd at least $M(M-2)/4$ pairs of rows have the same weight parity and need at least one additional differing bit. This proves both lower bounds. For six labels take all ten balanced cuts of six points for distance six. For eight take all seven nonzero linear forms on three bits for distance four. The [displayed binary columns](../artifacts/campaign59/spirallimits.json) give optimal residual distances by restricting and puncturing the seven forms, or removing one balanced cut to reach distance five on six labels. Concatenating complete periods and the residue proves equality. Thus at $d=6$ the extra flag makes the 109 to 110 transition worth one bit, from eleven to ten. Without it both prices were nine. The [physical copy requirements](campaign57_freeprice.md) are independent of these damaged index bits.


## Where the mode is worth telling early

[Forecast](fiftynine/spiralorders.md) · [Calculation](fiftynine/spiralorders.py) · [Archive](../artifacts/campaign59/spiralorders.json) · [Switch and order checks](../test_composition59_spiralorders.py)

Use the [actual four menus at nine steps](campaign58_preview.md#5-from-a-common-instruction-to-a-common-reader), including both based and free requests for all 1,680 inputs. Installation selects $h$ menus on which a protected bit will disclose the mode before ordering the sites. Elsewhere require the same order for both modes. Keep the revision option at fee $P$ after mode disclosure. Price the *remaining* excess over separate orders. This isolates the value of the reserved channels before adding any price for the channel itself.

| $h$ | Worst excess if installed after the fee | Best fixed menus | Worst excess if installed before the fee | Best fixed menus by regret | Worst regret |
|---:|---:|---|---:|---|---:|
|0|457/2|none|457/2|none|0|
|1|447/4|2|447/4|2|196/3|
|2|230/9|2,3|1354/15|0,2|85|
|3|38/5|0,2,3|440/7|0,2,3|440/7|
|4|0|all|0|all|0|

Menu indices start at zero. Regret compares with the best $h$ available **at the same fee**. At the old peak $P=201/4$ the four contributions in order are $19,0,467/4,371/4$. The largest two at that price still give the best fixed absolute guarantee. Their regret, however, peaks at $1277/15$ at $163/15$, strictly above 85. Thus optimizing the old worst fee gives the wrong answer for two reserved channels if the future objective is regret. Three channels almost suffice when purchased late, yet leave a compulsory gap above 62 when fixed early.

For each menu subtract both separate lower envelopes from its joint lower envelope at all 144 prices containing the old breakpoints. The sum reproduces every old total. All four contributions are affine between successive breaks and constant beyond the final price. Add every interior crossing between two contributions, obtaining 154 prices. Between them the best choice of $h$ largest contributions is unchanged. For any proposed installation, both the excess and regret are affine there. Checking the endpoints is therefore exact over the whole half-line, including all ties.

## Paying for changing an installed name

On the [625-site chronology](fiftyfive/turnboard.py) keep the installed 42 labels and all conflicts arising through earlier centres. The addresses counted are the 609 sites with a conflict. Allow any matching of the new names to the old alphabet. Suppose one can retire one through four names. What is the least number of physical sites that must change labels?

| Names left | Least retired population | Certified lower bound on moves |
|---:|---:|---:|
|41|9|14|
|40|19|23|
|39|29|33|
|38|39|42|

For a move cap $b$ enumerate all retired name sets of the prescribed size with at most $b$ occurrences. Every occurrence must move. Let $M$ be the set already known to move on a branch. A site in $M$ must use some surviving label different from its own. For each such choice its neighbors with that old label must also move. If no choice survives with empty blockers, branch on adding the whole blocker set of one choice, rejecting growth past $b$. This is a necessary test. It ignores conflicts among the new assignments inside $M$. The [bounded calculation](fiftynine/spiralorders.py) exhausted every cap strictly below the third column before reaching the declared 600-node stopping point **at** that column in each case. This gives lower bounds conditional on a successful retirement, without establishing even the existence of the smaller colourings.


## Four releases among the 288 inherited sites

[Forecast](fiftynine/spiralseam.md) · [Calculation](fiftynine/spiralseam.py) · [Records](../artifacts/campaign59/spiralseam.json) · [Checks](../test_composition59_spiralseam.py)

This price has a different unit. A **release** permits one site to ignore its inherited equalities in every window. The site itself stays, as do all its physical conflicts. Keep the four [earlier windows](campaign57_turnglue.md), the last with its actual shift and omitted point. Keep also the [27-site obstruction](campaign58_preview.md#4-a-very-small-seam-can-keep-a-39th-name-alive) demonstrating that even 261 poorly placed releases can retain a need for 39 names.

Any viable release must hit $L=\{177,454,466\}$. Without hitting $C=\{192,206,220,234\}$ the surviving equalities through these four sites force 178 and 393 to be released, then one of 467 and 560 by their mutual conflict. Thus at budget four start either with a pair from $L\times C$ or with one of those six complete sets. The search contracts retained equalities. A conflict internal to a contracted block requires hitting that block before continuing.

A clique of 39 contracted blocks gives a smaller branching rule. Shrink each block to a connected subblock, keeping at least one conflict to every other retained subblock. Use the actual inherited equalities on the shrinking vertex sets to test connectedness. A release set must meet a nonsingleton of this smaller clique. Any other release preserves its full obstruction. On the last release from a 39-clique, keep the 38 untouched subblocks. Their new components need 38 different names. Preassign these and propagate singleton lists, deleting a forced name on all its physical neighbors. An empty list excludes that case. The separate corner check at 177 uses the two incompatible forced partners 454 and 466 even if the inheritance at 177 has already been released. Where needed the search rebuilds the exact clique test on the full contracted board. Counts of visited release sets are therefore counts **after** the reductions and repeated-set removal.


The computation visits 3,522 sets. Twelve pairs and 174 triples have cliques of at least 39. Four triples need the corner argument. Among the fourth releases, 1,384 fail the corner test, 1,214 expose a 39th block against the surviving 38, and 209 more fail by forced colors. Rebuilding the clique adds 301 exclusions. Exactly **224** sets remain. The first six attempted colorings with a budget of 18,000 conflicts each all ended without verdict. They are still in the unresolved list.

This gives an exact intervention. **Protect sites 165 and 179** against release. Then four releases still require **39** names. Every one of the 224 remaining sets hits that pair, and the old placement releasing only 177 and 206 still works. A second pair hit by every survivor is 177 and 466. They are not interchangeable for the upper bound because the old witness spends 177. No individual site hits all remaining sets. For example 177 belongs to 216 of the 224, and in the other eight, 466 is always released. These are counts of the remaining obligations, without claiming 38 feasible on any one of them.

## What are the new deep connections between the recurring lines that the past campaigns revealed?

The [integer wave tests](campaign59_spiralfield.md) change the answer by erasing precisely the signed information of a narrow physical set. A similar intervention in the product experiment predicts an unresolved phase at three. The reverse implication is unexpectedly strong. A mixed *physical triple* forces survival of a needed common frequency because the complementary Fourier transform stays invertible modulo three. On signed prefix records this gives a full inverse even with missing frequencies. It does not imply identifiability of the aggregate prime signal. Test the reverse transfer on an actual annular ±1 record by retaining the frequency graph and discarding all other mixed observations, then replay each authorized physical loss.

The [return histogram](campaign59_spiralreturns.md) can price a lift at zero from its endpoints. Here equal powers need another frequency, and a mode flag has three different prices according to its deadline. The [four walks](campaign59_spiralwalk.md) add a fourth constraint. A profitable choice after being told the tuple can still lose against the price of discovering it. These cases suggest testing both the timing and physical admissibility of every alleged zero-cost reference.

## Research omissions and constraints

### Policy restrictions

None for these measurements.

### Interrupted investigations

The first unreduced four-site clique traversal was stopped for repeated expensive recomputation. The replacement contracts inherited blocks, branches on smaller surviving witnesses and reuses the 38 unaffected colours. The same chronology and release choices remain in force.

### Mathematical obstacles

Unrestricted simultaneous and immediate message minima and the undisturbed 625-site chromatic gap remain open. The higher-frequency pair proof leaves frequencies 1 and 2 at odd lengths open beyond the finite census. The complete signed product result does not settle every even-length sign-blind case. The four-arm limit assumes $3m-e\to\infty$. At bounded distance from three minimal gaps, the neglected terms compete at the main scale.

### Technical limitations

The ten, twelve and fourteen single-record test uses modular nonzero witnesses. It excludes no longer cancellations or new laws for mixtures. The support-graph argument concerns exact signs and exact powers. The 600-node cap in each retirement problem decides only the lower bounds shown. Six capped coloring runs leave all 224 unresolved four-release sets in play. Reoptimization of the earlier nine-step installations and traffic on other chronology boards is outside the quoted prices.

### Scope deviations

Use [the separate stream work](campaign59_plan.md) for directory, checkpoint and payload prices. Here the traffic calculation fixes the physical menus from the preceding campaign and adds a protected early mode channel on a subset. The signed reconstruction proof uses all lags at its permitted lengths. Continue the shortest sufficient family, one genuine undetected angle error, the first three-gap regime and the release frontier.
