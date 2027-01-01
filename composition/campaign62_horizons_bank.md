# Which purchased rows can be allowed to disappear?

[Forecast](campaign62_horizons_predictions.md) · [LXI integral criterion](campaign61_horizons_integral.md) · [LXI hint and contact experiment](campaign61_horizons.md#a-sharp-full-bank-test-for-two-separated-hints)

## One final vulnerable purchase on each Catalan board

[Full checks](sixtytwo/horizons_stocks.py) · [Syndromes](../artifacts/campaign62/horizons_stocks.json)

Use the actual ordered signed rows, including both entrants and every old spare. Require recovery at both two and three from any four erased readings including the new purchases themselves. The minimum added stock is **one row** on each board. The physical indices below are zero based in the original receiver.

| States | Already installed | Binary supports left | Available purchases | Successful single purchases | One winner |
|---:|---:|---:|---:|---:|---:|
|132|152|8|84|2|156|
|429|456|4|36|1|475|
|1,430|1,464|3|292|35|1,484|

Here is why one bit per bad support is enough. An erased word difference is a vector supported on the erased positions in the kernel of the relation matrix. Every nonzero binary one of weight at most four comes from two distinct sets of size at most two with equal syndrome. Taking all symmetric differences within each tie class gives exactly the displayed support lists. **Every one has weight four.** In particular damaging the new purchase leaves at most three old coordinates damaged, already recoverable. Otherwise its reading must change on every listed word. On the first $n$ dates the square is invertible modulo two, so convert each possible purchase by that inverse and dot against the initial part of each difference. This gives the counts above, and proves impossibility at zero. At three the previous installation already works. As an independent test compute both relation bases afresh and compare all zero, singleton and two-term projective syndromes on the augmented installation. The last ternary comparison involves 2,146,226 keys.

The reverse test matters. Removing any one of the four losses in a listed obstruction disables it, whereas replacing a loss by the newly bought row is harmless. Simply adding one binary check would fail against an old weight-three obstruction regardless of its signs. This identifies the exact extra hypothesis needed to transfer a safe-spare set cover to a vulnerable-spare one. No integral inverse estimate follows from two fields alone.

## A dependent row missing two characters

Keep the [integral Walsh lift](campaign61_horizons_integral.md#the-direct-exterior-test-in-arbitrarily-high-dimension). Pin all seven nonzero translation frequencies to nuisance frequency zero except the first one or two coordinate rows. The remaining rows force the first-moment function to vanish after normalization. In an exceptional row allow the whole $j$-cube except $0,h$ with $h\ne0$, $j\ge3$.

Write its Walsh sum as $W=1+4u$ from the modulo-four moment test. Missing both characters is equivalent to zero sum of $W$ on **each** half $h\cdot z=0,1$. Thus each half must have $u$-sum $-2^{j-3}$. Its parity is the only constraint on the binary residue, since one can change one entry per half by any even number. Inversion over the translations still requires the sum of all residue functions to vanish pointwise modulo two. For a single exceptional row this forces constant residue. At three bits it is impossible, giving index two by the earlier rank-three pullback. At four bits and above one can use residue zero and place $-2^{j-3}$ at one point of each half. The index is one. This remains true for a pair of omitted characters neither of which is zero, trivially, by taking $W=1$.

At three bits take two exceptional rows missing $(0,h)$ and $(0,k)$. Choose $v$ with $h\cdot v=k\cdot v=1$, possible also for equal directions. Use $u=-[z=0]-[z=v]$ on both. Both half sums and inversion hold. The index returns to one for all 49 ordered pairs. Equivalently a quadratic residue on three bits supplies a linear functional on the slicing directions by taking half-sums modulo two. The monomial $z_i z_j$ contributes the complementary coordinate of $h$. One full polar therefore controls both defects at once. The test by integral saturation repeats all 22 single cases in dimensions three and four, all 49 doubles and the six physical edit functions on 168 frames.

For a **new marked intervention** retain zero on a request $i$ exactly when the transported first controller with final edit one fails there. Otherwise remove zero as well as $i$. Failure occurs precisely at $u=T^{-1}111$. The seven prices are two except for a unit there. In reverse a price query answers that edit. This coupling explicitly uses the edit condition as the menu selector. It cannot be inferred from signed multiplication. Each of the eight sign tables still admits all seven price vectors, and the 56 sign and price pairs each retain three distinct full controller functions. Replacing the nuisance cube by four bits destroys even the price difference.

## What survives when every row can be exceptional?

Keep any number of exceptional rows among the seven. The others have just nuisance frequency zero. Each exception $r$ omits exactly $0,h_r$ and permits every other nuisance frequency. The exact index at three nuisance bits is **two if the exception count is odd and all its directions coincide, one otherwise**. At four bits and above the index is always one. In particular at three bits seven identical defects still obstruct a unit although no constant rows remain to pin the first moment.

**Necessity without any choice of first moment.** Suppose a unit $f$ exists at three bits and all defects use $h$. Then
\[
        \sum_{r\ne0}W_r(z)=8 f(0,z)-1.
\]
Over one four-point half of $h$ the right side sums to four modulo eight. Every exceptional row contributes zero. Every other row is a constant odd integer, contributing four modulo eight. Thus there must be an odd number of constant rows.

**Sufficiency.** We can construct a unit with zero first moment whenever the test passes. Use $W=1$ on the constant rows, and $1+4u_r$ on each exceptional row. For three bits take the binary vector space $E$ of even-cardinality subsets of the eight points. The allowable residues $v_r=u_r\bmod2$ are exactly the affine hyperplane in $E$ given by
\[
            h_r\cdot\sum_{z} z v_r(z)=1.
\]
Indeed this is the odd parity condition on both halves, and either half-sum lifts to $-1$. The map into the three-bit space in this test is onto by taking pairs $\{0,z\}$ and the empty set. If two directions differ, the two corresponding hyperplanes have direction spaces summing to all of $E$. Hence these two residues can cancel the sum of any others. With a single direction and an even count just pair equal residues. In either case inversion is integral. At four bits and above take all residues zero as before.

**Attaining two.** For the obstructed case choose a plane $R$ in the translation frequency space avoiding a lone exception or spanned by two exceptions. Map it linearly into nuisance frequencies by $T$. With no exceptions on $R$ use zero. When just two of its three nonzero rows are exceptional send these two to the same permitted nonzero frequency and their sum to zero. With three exceptions use a plane avoiding $h$ and map isomorphically to it. Put $W_r(z)=2(-1)^{T(r)\cdot z}$ on $R$, zero elsewhere. Inversion gives the indicator of a two-point fibre at every $z$. This proves the claimed price. The [direct integral check](../test_composition62_horizons.py) uses between one and seven exceptions and changes just one direction, including the completely unpinned case.

## A third omission makes a line visible

On the three-bit nuisance cube allow each exception to omit $0,h$ **or** $0,h,k$ for distinct nonzero $h,k$. Keep all other rows pinned to zero. Write $U_r$ for the span of the omitted frequencies in an exceptional row and $I$ for the intersection of those spans. At a three-hole row write $v_r$ for the unique nonzero vector annihilating the plane $U_r$ and $b_r=h+k$ for its surviving nonzero frequency within that plane. Use $m>0$ exceptions.

**Linear criterion.** Seek a linear $A:Q\to G$ with $rA=0$ on every pin and, for each nonzero $\ell\in I$, require
\[
     m+\sum_{\substack{r\ \mathrm{three\ holes}\\ b_r=\ell}}
                 (1+r A v_r)=0 \pmod2 .
\]
The price is one precisely when this system is consistent. It is two otherwise.

For example, when all seven rows have three holes on the same plane, colour the seven nonzero translation frequencies by $b_r$. A unit exists precisely when either **all three colour counts are odd** or **one projective line has all three colours**. Indeed $Av_r$ has a common value, either zero or annihilated by exactly one line of three nonzero rows. For $r=1,\ldots,7$ in binary mask order the lists
\[
        (1,2,3,1,1,1,2),\qquad (1,1,3,2,1,1,2)
\]
have identical colour counts and prices one and two, respectively. On the first use the line $1,2,3$. On the second every line through 3 repeats its other colour. The [direct saturation check](../test_composition62_horizons.py) keeps the actual geometry of this placement. In reverse a price query decides existence of a three-colour line for these counts.

**Proof of necessity.** Suppose a unit exists with first moment $x$ and translate to take $x(0)=0$. Then $W_r(z)\equiv(-1)^{r x(z)}\bmod4$ and $r x=0$ for every pin. In each three-hole row the sums of $(-1)^{b_r(z)}W_r(z)$ over the four pairs parallel to $v_r$ are equal to one common even integer $s_r$. This follows by the three missing Fourier coefficients on the quotient plane. Thus $r(x(z+v_r)+x(z))$ is constant, say $e_r$, and $s_r/2\equiv1+e_r\bmod2$.

When $I$ is nonzero choose any nonzero member and let $P$ be its kernel. All these $v_r$ lie on $P$. Interpolate $A$ by taking the values of $x$ on a basis of $P$, and zero on a complementary basis vector. Then $rAv_r=e_r$ even at the third nonzero point of $P$, since that point is the difference of the two basis elements. This works simultaneously for the whole test and respects every pin.

For each nonzero $\ell\in I$ sum over its zero half. A three-hole row with $b_r=\ell$ gives $2s_r$. Every other exceptional row gives zero. Every pin gives four modulo eight. But the sum over all seven rows must give four modulo eight, by the earlier inversion identity. This gives exactly the stated equations.

**Proof of sufficiency.** Set $W_0=1$, use 1 at each pin and take
\[
             W_r(z)=(-1)^{rAz}(1+4u_r(z))
\]
otherwise. We specify the allowable residues $t_r=u_r\bmod2$ directly. They form a coset of the even-total tables $t$ whose moment $M(t)=\sum_z z t(z)$ annihilates $U_r$. To see this in each row, use the following two constructions.

* With two holes, require zero sum of $W_r$ on each half. The signed sum of $u_r$ on either half must equal minus one quarter the sum of $(-1)^{rAz}$ there. The latter sum is zero on both halves or a signed four on both. Hence the two prescribed parities agree, giving an even total and a prescribed $h M(t_r)$. Changing one lift by an even number achieves each required sum.
* With three holes put $c=b_r+rA$. When $c(v_r)=0$, the sign $(-1)^c$ is constant on a pair. Equal pair sums for $(-1)^{b_r} W_r$ require that the binary pair parities be the function $c$ of the quotient point plus a common constant. Both choices lift by taking the common signed sum to be 2 or $-2$. When $c(v_r)=1$ the signs differ on each pair, so the pair parities must be constant, and both choices lift by taking a common sum of 0 or 4. In either case these prescriptions have even total. The difference space consists exactly of tables with constant pair parity, equivalently even total and $M(t)$ annihilating $U_r$. Indeed on the four quotient points total and both coordinate sums vanish precisely for the two constant functions.

Thus a translation of the desired residues is available by any element of the indicated direction space. The moment from even-total tables is onto, and the sum of the annihilators of the $U_r$ is the annihilator of $I$. Consequently residues summing to zero exist exactly if their aggregate moment vanishes against $I$. To compute this test, sum $W_r-(-1)^{rA}$ on the zero half of each $\ell\in I\setminus\{0\}$. Modulo eight it is four times $\ell M(t_r)$, by the even total. The seven uncorrected characters together sum to $-1$ modulo eight pointwise. The actual half sums were computed above with $e_r=rAv_r$. This gives the displayed equations even when no pins remain. With zero aggregate residue, inverse Walsh transformation is integral by translating by $Az$ and applying the earlier eight-point inversion.

To see price at most two, use the plane construction above. When two exceptions on the plane have to agree, their allowed sets have size at least five in an eight-point space, so meet. When all three are exceptional fix any allowed first image. The allowed second images and those translated back from the third again meet. This finishes the criterion for both sorts of holes together.

## Two deaths before the stream hint

[Construction](sixtytwo/horizons_bank.py) · [Loss and jitter receipts](../artifacts/campaign62/horizons_bank.json)

Use the original independent streams and sides of sizes $m,m+1$. Two distinct addresses die permanently just before the stream is disclosed after pair $a$. A further report can be missing. Its side is known only after pair $b$. Put $h=b-a$, $q=m-a$, $t=2q$ and $k=2a$. For $h\ge2$ the following sufficient range has **exact minimum write price**
\[
 t-1\le k\le 2^t-t-1,\qquad
                 m+2a+b+2\quad\text{writes}.
\]
The same price applies at $h=1$ at least for $t\ge12$ and $t+5\le k\le 2^{t-9}-t+23$.

Any admissible installed word at destruction must have ternary distance four across all $3^k$ inputs. Puncturing one position then applying disjoint radius-one balls gives the nonlinear necessary inequality $1+4m\le3^{2q}$. Even a single spare pair $q=1$ fails for $m>2$, and the remaining $m=2$ would give nine words of length five and distance four. The $36$ pairs would require total distance 144 versus at most $5\cdot27=135$. Every independent arrival before the hint needs two writes against one immediate loss. The very last one needs four, as the schedule is data independent and any three changed positions could vanish. Subsequent requested arrivals need two until side disclosure and one thereafter. This gives the lower price.

**A cap with a writable order.** Take columns $(y,1-|y|)$ in ternary coordinates for binary $y$ of length $t$. They lie in the affine chart with sum one. No three are collinear since the third point of any line through two different cube points has a 2 in a differing coordinate. Use $y=0$ and all singletons as check columns, the coordinate points. Select $k$ others, including $\{i,t\}$ for each $i<t$, ordering by first occupied coordinate and ending at $\{t-1,t\}$. Store each incoming systematic trit and update only the check of its first coordinate to the current indicated linear sum. Each prior systematic appears in a current check. On the last arrival write all three remaining checks and the systematic position. The chosen order has already completed all earlier checks. The code has the given parity columns up to signs, so every three losses are allowed.

**After destruction.** Use $a$ systematic positions per side. Retain all surviving systematics and replace any missing ones by as many surviving checks among the first $t$. Two missing systematics have independent nonzero binary supports. With just one missing the support has at least two positions. Thus in either case the retained entries are a basis. For each of the $h$ new trits use one systematic write and one running sum of retained basis entries and all new trits so far. The previous bank remains readable until the first such update. The new basis and sum tolerate any one missing report throughout.

If side $s=0,1$ has $d_s$ deaths and $c_s$ retained entries, at most $a+h+s-d_s-c_s$ more slots may be used there to preserve $m-b$ positions for the final arrivals on either trusted side. Since $c_s\le a+d_{1-s}$ these caps are nonnegative for $h\ge2$ and sum to $2h-1\ge h+1$. This pays for all $h$ new systematic positions and their running check.

**A one-step gap.** Here the same budget is one slot short. Partition the first nine check coordinates into three consecutive triples $(i,j,l)$. For each use in order the four supports $ij,il,ijl,jl$, followed by $\{l,t\}$. Give the first two systematic positions of this group to side zero and the next two to side one. Keep the remaining assignments alternating by arrival parity. On coordinates ten through $t$ select all required supports $\{i,t\}$ there and fill to $k$ with any remaining subsets of size at least two on those coordinates. The stated range counts exactly these choices.

At most two of the triples contain a check used to repair the basis. In a third, none of its first four systematics can have died, or its corresponding pivot column would be zero. Their coefficients are zero in all retained checks. Each side contains one such systematic of each stream, so drop the unrequested one on side zero. This removes one coordinate, and the remaining basis spans the requested stream. It also raises that side's cap by one. Both caps are now nonnegative and sum to two as needed. The archive checks every triple of lost positions and every repair basis and split on four boards, including $(a,q,h)=(9,6,1)$. The shortened ball bound and these constructive ranges leave a gap. As before the two genuine correction charts are prefix bijections of the same input. They do not have $3^{2a}$ independent histories.

## Sharp jitter in the limiting contact

Retain the integrated contact, its concealed permutation, one false scalar and one erasure. Allow each nominal sample time $i$ to move independently in $[i-\delta,i+\delta]$, with independent choices in the two competing histories. Write $F_j(t)=\int_j^\infty e^{-Ct w^{2d}}dw$, $C=8\sin^2(\ell\pi/5)$, off-five $\ell$ and $d\ge2$.

For unknown common positive gain on the five-date board the **first failure in the limiting experiment** is the unique root in $(0,1/2)$ of
\[
  \frac{F_1(4+\delta)}{F_1(5-\delta)}
       =\left(\frac{5+\delta}{1-\delta}\right)^{1/(2d)}.
\]
Two matching entries after scaling require equal ratios. On the zero-displacement chart the largest possible ratio is the right side by scaling the integration variable. On the other chart the smallest ratio is the left side. Indeed log convexity by Hölder makes equal-length log drops smallest at the last interval. The ratio strictly decreases with jitter while the competing maximum increases. At zero the old strict gap holds. At a half the left side is one. Equality lets the first and last times on one chart match the last two on the other with one common rescaling. Distance three then permits the two faults to hide everything. With known gain and four dates the first failure is instead $F_1(1-\delta)=F_0(4+\delta)$, a unique crossing in $(0,1)$, by the same range test on a single common value.

Strict margins below each threshold persist for the actual small-parameter contact by uniform convergence on compact positive time intervals. Above threshold one obtains an actual collision by continuity between a strict reversed comparison and zero jitter. This does not assign the limiting equality to a fixed nonzero parameter. The archived quadratures illustrate the former threshold and repeat the old retimed collision. The spatial reflection remains invisible and the off-five condition remains necessary.
