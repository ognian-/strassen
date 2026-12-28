# An eighth-order compass test sees the power of neighboring products

[Prediction](fiftysix/order_eight.md) · [Earlier transfer](campaign55_pressure.md) · [Signed experiment](fiftysix/compasspairs.py) · [Results](../artifacts/campaign56/compasspairs.json) · [Old controls](campaign56_ordercheck.md) · [Integer jets](campaign56_slotguard.md) · [Metric comparison](campaign56_twolimits.md) · [Checks](../test_composition56_compasspairs.py)

For periodic real unit signs $\sigma_j$ summing to zero use the exact complex maps $z\mapsto z^2+t e^{i\theta}\sigma_j$, averaging the dimension over the compass $\theta$. Choose the same last physical step on the two walks. Within the class of **equal cyclic powers**, every mean coefficient through degree seven agrees. Degree eight sees the cyclic power of the sign-change record $\tau_j=\sigma_j\sigma_{j+1}$. A discrepancy first occurs at length 16 in this balanced sign test. The price of measuring the first responsible pattern grows on a family with matched cyclic windows.

## Explicit formula

Let $n$ be the period. Put $D_h=\sum_j(\tau_j\tau_{j+h}-\tau'_j\tau'_{j+h})$ and extend periodically. Then the difference in the degree-eight coefficient of the angular mean of the dimension is
\[
 \frac{1}{n\log2}\left[
 \frac{189}{512}D_2+
 \sum_{h\ge3}D_h\left(
 \frac{567}{256}2^{-h}+\frac{603}{64}4^{-h}
 +\frac{63}{4}8^{-h}+9\,16^{-h}\right)\right].
\]
The series reduces to four finite geometric sums. Identical neighboring-product powers force agreement here too. This is a weighted functional, so unequal powers alone are insufficient evidence of a split without evaluating the sum.

### Why these patterns and no others

Use the [normalized inverse transfer](campaign55_pressure.md#direct-inverse-branches-and-the-fifth-and-sixth-orders) on a long run, then take log growth per period. An event at date $j$ contributes bidegree $(p_j,q_j)$ and compass charge $p_j-q_j$. To finish in harmonic zero a path starting in harmonic zero needs
\[
     \sum_j 2^j p_j=\sum_j 2^j q_j,
\]
by iterating the harmonic rule $m'=m/2+p-q$. Equality implies the divisibilities needed at intermediate steps. Mean compass also requires equal total sizes. The product of sign letters depends only on positions of odd total multiplicity. These conditions also hold after multiplying contributions in the formal logarithm.

Cancel common powers from the two equal sums. With at most three powers on each side, a nontrivial equality requires a duplicate on both sides. Otherwise one side is already the unique shortest binary expression. Thus at most two dates have odd multiplicity. Summing translates gives just constant and two-point data. This works at every trial dimension near one.

For four terms per side a genuine four-date pattern requires no cancellation and an odd pair of dates on each side. The reduced binary sum cannot have weight four. At weight three, each side splits one power into two equal halves and a common power remains. At weight one the two expansions into four terms are four identical quarters or one half, one quarter and two eighths, so at most two odd dates remain in the comparison. At weight two each expansion splits both powers once or one power twice. The former has no odd dates. The latter splits different powers on the two sides. With distinct terminal dates $i,i+h$, the variable sign is therefore $\tau_{i-1}\tau_{i+h-1}$. At $h=1$ it reduces to a two-point reading. This argument uses ordinary dates before periodization, so repeated visits around a short cycle are included.

### The weight of one pair

In increasing time order the two local patterns are the charges $(2,1,-1)$ and its negative, starting $h$ dates apart. Write $a=s/2$, $b=a(a+1)/2$, $P=b(a+1)a$. An isolated pattern goes from harmonic zero through $2,2,0$, with radial exponent 2 after each event. Its weight is $P$. The opposite pattern has the same weight. For $h\ge3$, the second receives exponent $v=16\cdot2^{-h}$ by halving on the intervening empty dates. Its weight is
\[
  F(v)=\tfrac12(a+v/4)(a+1+v/4)(a+1+v/8)(a+v/16).
\]
In the logarithm subtract $P^2$ for the disconnected contribution. Indeed a proper harmonic-zero subpattern requires a carry, hence at least three units of total degree. Each isolated three-event pattern closes only after its last event. More explicitly, on the positive side there are powers $1,1,2,2^{h+2}$, on the negative side $4,2^h,2^h,2^{h+1}$ after translation. The only proper nonempty equal subsums for $h\ge3$ are the two disjoint local equations. At $h=2$ the repeated negative powers give the same split as a pair of monomials, counted once in the logarithm. The two orientations give $2P(F(v)-P)$ at $h\ge3$. At $h=2$ the touching events combine to a single charge $-3$ or $3$, giving
\[
  2\left[b(a+1)\frac{a(a+1)(a+2)}6(a+3/2)(a+1/4)-P^2\right].
\]
Evaluation at $s=1$ gives the displayed kernel.

For justification of the limit, use a finite incoming constant and extract the terminal angular mean at radius one. The homogeneous recurrence of the normalized finite transfer has the same even modes and radial moments as the periodic solution. Nonzero harmonics die after finitely many halvings at each fixed degree. Nonconstant zero-mode radial moments contract by at least $1/2$ per step. Induction through degree eight, subtracting lower-order products, gives a summable transient bounded by a fixed polynomial in time times $2^{-t'}$ at date $t'$. Thus the formal log per lap converges coefficientwise. The pair weights above are summable after the product subtraction. The total-degree remainder argument from LV applies at cutoff eight and gives the coefficients for sufficiently small complex perturbations of each fixed cycle.

For the pressure-zero conversion, the second coefficient is compass independent, the third vanishes identically since $\sum\sigma=0$, and the entire fourth coefficient agrees as a function of $s$ and compass by the common sign correlations. Odd orders have zero compass average. The mean sixth order agrees as a function of $s$ by the binary argument. At degree eight, lower products involving the fifth order would need degree three, which vanishes. The sixth order and its derivatives couple only to a compass-independent common second coefficient. Thus only the displayed pressure difference divided by $n\log2$ remains.

## First split and growing windows

The length-16 example is `++++-+--++----+-` against `+++++--+-+--+---`. Each closes with $-1$. The product-power differences at lags $3,6,10,13$ are $-16,16,16,-16$ and all others vanish. Exhaustion up to length 14 with last sign fixed finds equal product powers in every equal-power class. A final $+1$ can be reduced to the same test by flipping every sign. The [full recursion](../artifacts/campaign56/compasspairs.json) independently gives the same rational pressure gap at 16 and on the next 24-site example.

For the [matched ring family](campaign56_twolimits.md), subtract three from each outer letter after alternating substitution by odd $m$. Replace each resulting $s$ by $(s,-s)$. This closes each pair, gives common last step $-1$ and multiplies the velocity polynomial by $1-z$ after doubling its exponents. Thus power still agrees. In $\tau$ the even entries are constant. The odd entries are minus the products of consecutive outer signs. Those products are constant except at the substitution boundaries. Directly from the two original length-12 words,
\[
   D_h=\begin{cases}
   8& h\equiv\pm4m\pmod{24m},\\
   -8& h\equiv\pm8m\pmod{24m},\\
   0&\text{otherwise}.
   \end{cases}
\]
Every geometric sum is strictly positive by grouping the four residues as $x-x^2-x^4+x^5=x(1-x)(1-x^3)$ with $x\in(0,1)$. The mean dimension coefficient gap is asymptotic to
\[
       \frac{8(567/256)}{24m\log2}\,2^{-4m}.
\]
The earliest physical product reading uses the two neighboring pairs at lag $4m$, spanning $4m+2$ sites. No shorter contiguous distribution suffices. Indeed $4m+1$ consecutive signs see at most $2m+1$ outer letters, whose windows match by LV. Interlacing a compulsory 3 in the ring model instead gives one more matched position, since a window ending on that fixed symbol carries no second orientation mark. This offset was corrected in the finite check. The same lag is used as input to [the guarded interpolation](campaign56_slotguard.md).
