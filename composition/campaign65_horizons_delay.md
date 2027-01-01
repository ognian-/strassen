# LXV · Removing the boundary and retaining one nonzero mode

[Forecast](campaign65_horizons_predictions.md) · [Earlier accounts](campaign64_horizons_delay.md) · [Three-menu correction](campaign64_horizons_delay.md#one-suffix-bit-can-suffice)

## Odd and even deadlines behave differently under a silent deletion

[Ordered words and finite test](sixtyfive/horizons_hidden.py) · [Prices and deletion distances](../artifacts/campaign65/horizons_hidden.json)

Keep three menus of four charts each and target Hamming distance $d$ between surviving records. At the prefix deadline only the menu must be identified. At the end recover the chart too. Allow no loss or one missing column whose position can differ between rival histories. Retain the old experiment with an intact marker and add an experiment with **no phase marker**. With no marker use the first $n-1$ received bits for the menu, so a later loss is equivalent there to dropping the last prefix bit. Compare the full records at their actual lengths at the end. This receiver assumes no free observation of whether a deletion has happened by the prefix deadline.

Put $D=d+1=2m+e$, $e\in\{0,1\}$. The first deadline is unchanged at $\lceil3D/2\rceil+[e=0]$. For even target $d=2m$ the old lower bound at $3m+2$ still applies, and the sharp suffix price **$3m+3$** still holds without the phase marker. Indeed the earlier construction uses the same prefix for every chart in one menu. With one rival losing a prefix position and the other a suffix position, take the last $s-1$ received bits of each. These are the two shortened suffixes with the first suffix position removed in the former case. The old suffix guarantee applies. With a protected suffix the old $3m$ at that first deadline is unchanged. The earlier controls at ten therefore remain 18 with vulnerable suffix, 15 protected, 12 with position disclosed and four clean.

For odd target $d=2m-1$ the first deadline is $3m+1$. The optimum suffix price under either marker convention is **$2m+O(1)$**. Thus even a one-unit change of target can increase the leading coefficient by half. In fact at $m\ge2$ write
\[
 n_*=3m+1+2e=\lceil(3D+2)/2\rceil,\qquad x=n-n_*\ge0,\qquad
 L=\max(0,D+e-3(x+1)).
\]
At **every** such deadline the two prices obey
\[
                         L\le s\le L+55 .
\]
At zero delay from $n_*$ the upper bound improves to $2m+16$. For even target this starts just one column beyond the earlier boundary, where the old proof forces a constant menu. The explicit estimates here allow a small interval of uncertainty. Neither a closed exact law for all delays nor the exact odd first price is claimed.

### A constant menu would have the wrong asymptotic price

For standalone four words at odd target the exact length under hidden loss is $3m+2$ for $m\ge2$. At one it is four, by $0000,1111,0011,1100$. At length three each of four words would require just one possible shortened word among the four available, which occurs only for constants.

Each pair needs ordinary distance at least $2m$ by shortening at a common disagreement. The sum bound gives length at least $3m$. At equality all three balanced column types occur equally and a transition between two types reverses a mismatch on a tight pair. Deleting different positions loses two there.

At $3m+1$ write slack for the ordinary distance above $2m$. A singleton column (up to complement) spends one of four possible total surplus units, a monochrome column spends four. With $u$ singleton columns and no monochrome, the slack degree at vertex $i$ is $2-u+2u_i$ where $u_i$ counts its singleton columns. Indeed its incident ordinary distance sum is $2(3m+1-u)+u+2u_i$. Odd slack edges form a complete bipartite parity cut. The only possible patterns up to relabelling are as follows.

| Exceptional columns | Slack edges |
|---|---|
|None|A four-cycle|
|One singleton|A star centred on that row|
|Two singletons|Double edge on those two rows|
|Four singletons|Each row once, all tight|
|One constant|All tight|

For the first line the three balanced partition counts are at most $m+1$ by the pair distances, with sum $3m+1$. Counts $m+1,m+1,m-1$ give two disjoint **double** slack edges. That possibility is ruled out directly. At a transition into the least frequent type the reversed mismatch pair agrees on a different type, hence is tight. The remaining counts $m+1,m,m$ give the four-cycle. In every retained line all three balanced types must occur when $m\ge2$, by solving the distances for their counts. In particular with two singletons the counts are $m-1,m,m$, and with four they are all $m-1$.

The following finite test permits arbitrarily many balanced letters of any of the three types. For each of twelve **ordered** pairs carry the current maximum $g$, initially zero. With previous bits $a,b$ and incoming $a',b'$, update
\[
 g\leftarrow\max(0,g+(2[a\ne b]-1)[a\ne a']).
\]
Require $g+[a'\ne b']\le1+\text{slack}$ at every step. This is the [two-endpoint deletion formula](campaign64_horizons_delay.md#later-anonymous-deadlines). Try all three balanced letters or a remaining exceptional letter, with either orientation. Store only the last letter, the twelve maxima, the set of types seen and the unused exception list. The five respective state counts after nonempty histories are 32, 104, 88, 230 and 26. None spends all exceptions and sees all three types. This proves impossibility even after relaxing counts. The repeated three balanced partitions with counts $m,m+1,m+1$ suffice, since each pair differs in two blocks and one shift can lose at most one per differing block.

### A movable interval on each of three groups

The [ordinary variation bound](campaign63_horizons_delay.md#lower-bounds-and-the-last-single-bit) at $D$ gives $L$. Every required ordinary pair must tolerate removing a common disagreeing bit, irrespective of the hidden date. This uses only the corrected lower bound. Keep both distance-six clean exceptions, with suffix six for four menus and four for three at prefix ten. The clean three-menu one-bit exception at distance nine and prefix seventeen still works as previously shown. The silent deletion is an extra obligation.

At $n_*$ set $r=\lfloor(m+1+e)/2\rfloor$, $t=m+1+e-r$, $c=m-1$ and $h=r-1-e$. Use the following three intervals. A number in brackets means any word of that weight.

| Menu | $2r$ | $c$ | $2t$ |
|---|---|---|---|
|$X$|$[r]$|0|0|
|$Y$|1|1|$[t]$|
|$Z$|0|$[h]$|1|

Here $X\le Y$ coordinatewise and the weight difference is $D$. Any two deletions in the respective records reduce this difference by at most one. The other distances are $r+h+2t=D+1$ and $2r+c-h+t=D+1+e$. In each such comparison the supports are separated in order, complementing both rows for $Y,Z$. If the shifted supports stay disjoint, at most two ones are lost. An overlap is possible only at the boundary, with the earlier support moving relatively to the right by one. Both deleted bits are then zero, giving a loss of two again. Hence **all** choices in each interval work for the prefix.

Put $q=\lfloor\min(r,t,h,c-h)/3\rfloor$. On every variable interval use the three balanced chart partitions repeated $q$ times each in successive blocks, then their complements in the same order. Use fixed padding for the prescribed weight. Pair distances in one menu are $4q$. Give the suffix three balanced blocks of size $m+3-2q$ each. The full ordinary distance is $2m+6$. Under a shift even across the seam each pair loses at most six disagreements. There are four differing constant blocks before the seam and two after. Every interior adjacency of such a block remains different within a shifted interval, so it loses at most one. Since $q\ge\lfloor(m-2)/6\rfloor$, the bill $3m+9-6q$ is at most $2m+16$. In particular the constant-menu transfer fails at large odd distances with either timing convention. The archive gives literal full checks, including $m=120$.

### Every later date with the same absolute error bound

Set $j=\min(\max(0,\lfloor(x-11)/2\rfloor),\lfloor(m-2)/3\rfloor)$. Construct the preceding board with $m'=m-3j$. If $j>0$, append to the **prefix** the punctured twelve-row array of length eleven and distance six, repeating each column $j+1$ times consecutively. Complete the deadline by constant padding. The net extra length over $n_*$ is $2j+11$ before padding for positive $j$. The extension contributes at least $6j$ even after a shift, since every pair differs in six constant blocks. An interval crossing a block division cannot lose more than the sum of the two separate worst losses. Compare the earlier part with one deletion in it and one on the opposite final bit, and the later part starting one bit late on the other side. The unused interface comparison is nonnegative. For within-menu pairs use the direct block bound on the entire record. The suffix price is at most $2m'+16$. Unless $m'\le4$, the unused delay $x-2j$ is at most twelve, giving the stated $L+55$.

For an exact finite test at a particular delay continue the ordered-pair recurrence **without resetting** at the seam in the markerless experiment. Keep the two maxima, largest previous loss, last bits and ordinary total. Check cross pairs at the prefix, then within-menu pairs at completion. Try all oriented columns, including singleton and constant cuts. This can change decisions even at a fixed ordinary price. The records $00\mid01$ and $01\mid00$ still differ after either marked-phase deletion but admit identical shortened records without the marker. Conversely the attaining upper bands above already buy protection across the lost seam.

## Five menus stabilize by 169

[Construction](sixtyfive/horizons_five.py) · [Integral columns](../artifacts/campaign65/horizons_five.json) · [Previous lower bounds and seeds](campaign64_horizons_delay.md#five-menus-with-all-four-chart-rows)

Return here to **clean** anonymous columns and five groups of four. In this section set $D=d+[d\text{ odd}]=2m$, $n'=n+[d\text{ odd}]$, $Y=3n'-5D$, $R=19m-5n'$. Always infeasible at $Y<0$, the price at $Y\ge0$ is
\[
              s=\max(0,R)+[R=1,\ d\text{ even}]
\]
at **every deadline from distance 169 on**, improving the previous sufficient threshold of 23,000. The least stable distance is in $[11,169]$. The finite residue list gives uncovered instances of the construction, with no inference of impossibility from their absence.

For the lower endpoint take distance ten, prefix seventeen. Equality at suffix ten would require every cross prefix distance and every internal full distance to equal ten, with each suffix column balanced in every group. As in the previous distance-six test, each group's three Walsh contrasts are orthogonal on the prefix with integer squared norms $5-c_i$, where $c_i$ is the suffix count of its type. These norms have the same parity even allowing singleton prefix splits. Indeed the four singleton counts on the group are equal by the internal distances, and the zero inner products with a fixed external row force the three balanced counts to have equal parity. The three norms sum to five so all three are positive. The fifteen contrasts are mutually orthogonal and perpendicular to the five means. The latter have diagonal twelve and off-diagonal minus three, rank four. Nineteen exceeds seventeen.

### A short supply of middle prices

Concatenate $E$ copies of the old $d=6,n=10,s=7$ construction **without its suffix**, varying its balanced type in each copy. In each menu the chosen type occurs twice, on its own two positions. Add three prefix runs of lengths $w_i$ on types $i=1,2,3$, using a Walsh sign of that chart multiplied by a different orthogonal sign row for each of the five menus. Lengths zero, eight, twelve and sixteen suffice. A run of length $w$ contributes $w/2$ to every cross distance. With $\sum w_i=4(7E-R)$ the new half-distance is $10E-R$. If type $i$ has been used on $u_i$ of the earlier copies, give it $10E-R-2u_i-w_i$ final copies. This gives exactly $R$ suffix positions common in type across the five menus, with every internal distance correct. The following cases have nonnegative final counts. The replay checks every pair directly.

| $E$ | $R$ | $Y$ |
|---:|---|---|
|2|2,3,4,5,6,7,8,10,12|$28-2R$|
|3|16,18|$42-2R$|

For $R\le0$ at the first adequate date $\lceil19m/5\rceil$, use twenty rows of signed arrays of orders 20, 24, 28, 32, 36, puncturing a constant column, and add order twenty as often as needed. This covers $m\ge5$. To make the receipts independent of any existence assumption the program gives the lists explicitly. Order 28 uses the field with $x^3=x+1$ over the ternary field. Order 36 uses the signed conference matrix of order eighteen. At even distance and $R=1$, concatenate the $R=2$ example of distance 36 with the zero-suffix $R=-1$ example of distance twelve. The result uses two suffix positions as required. Add order twenty arrays for all further steps of distance ten.

### Two negative columns can share a repair

At odd distance seven with two groups against three start with fourteen balanced prefix cuts of the prescribed parity and a single suffix bit as in the earlier trade. Require the previous distances eight in the first class, seven between classes, and eight in the other class except for a pair in the same group differing in the last bit, where six suffices. Subtract the initial distances and divide by two. Every vertex of this signed residual graph has zero incident sum.

Use the earlier alternating-square correction. Choose positive edges $ij,kl$ and a negative $jk$, preferring also a negative $il$. For the associated cuts $S+ij,S+kl$ to subtract, require the first to be present up to complement and use the same filler $S$ of size eight in both. Add $S+il,S+kj$. Prioritize paying both subtractions out of existing stock when available. This is a finite construction on the displayed seed, with no general termination assumption. It gives 21 corrections. To clear deficits, any two balanced cuts meeting on five rows can be the first two columns of the **same** order-twenty array by a row permutation. Each two-bit pattern appears five times in both lists. Match these deficits first. Only eleven arrays are needed, yielding
\[
                         (d,n,s)=(117,223,1).
\]
This certificate is positive. The signed trades alone would give no such conclusion.

Finally concatenate the old singleton seed $(Y,R)=(1,66)$, the earliest seed $(0,7)$ and the full seed $(7,0)$ freely. For $R\ge396$ take $Y\bmod7$ singleton seeds and use the last two for the rest. Otherwise subtract multiples of seven from $R\ge2$ down to the range 2 through 8. The middle supplies all of those when $Y\ge24$, since $5Y+3R=7m$. Thus for $R\ge2$ only $Y<24$, $R<396$ need checking, implying $D<372$. The archived loop through 500 checks every eligible first or earlier date down to $Y=0$ and all the single-bit progressions. It also tries the other listed middle prices and zero through six singleton seeds. Puncturing a prefix column at odd distance preserves every attained price except the separately handled $R=1$. The last open case for these constructions is $168,281$. The first actual stable distance remains undetermined.

## Every antipodal rectangle is recovered, even when a spectral strip fails

[Lags and exact polynomial remainders](sixtyfive/horizons_lags.py) · [Sparse witnesses](../artifacts/campaign65/horizons_lags.json) · [Previous dyadic theorem and control prices](campaign64_horizons_delay.md#reversing-the-deletion-test-on-the-lag-rectangle)

Let $n=Nr$, $N=2^m\ge16$, $r$ odd and $h=n/2$. Delete $D=\{\pm u,\pm u+h\}$ with odd $u$, together with zero and even lags equal to two modulo four. Use the earlier $a_{i+n}=\epsilon a_i$, $M_j(i)=a_i a_{i+j}$, $C(j,k,t)=\sum_i M_j(i)M_k(i+t)$ on even lengths. The full rectangle result holds for **every** $r$. In contrast, for negative terminal the stronger division through length four on a completely missing half-length strip works on every word **exactly when $r=1$ or $r$ is prime**. Failure of this particular division is a statement about one anchor and one deletion pattern.

As before the only unknown translations have $t,t+k\in D\cap(D+j)$ after re-pairing. Since $h\nmid4u$, one length is $h$, and neither is four. Exchange the lengths by translation reversal as needed. At positive terminal use the known product of marginal sums, since the missing two or four terms coincide. At negative terminal put $V=M_h$, $\eta=M_4$. Then
\[
          V_{i+h}=-V_i,\qquad V_iV_{i+4}=\eta_i\eta_{i+h}.
\]
Each residue class modulo four has product of its $\eta$ entries equal to minus one by telescoping. Thus $\eta$ has nonzero transform at every primitive $N$th root. Indeed cancellation would force equal sums of the $r$ entries in each residue modulo $N$ and the opposite residue by reduction modulo $1+X^{N/2}$. Pairing these equal counts forces an even number of negative signs in each class modulo four.

At one such frequency use the correlation identity
\[
 \widehat C(h,k)\widehat C(4,4)=\widehat C(h,4)\widehat C(4,k).
\]
The missing entries at $u,-u$ have the opposite entries at their antipodes. After subtracting the known terms, the two real unknowns therefore multiply twice the two conjugate powers of the primitive root. Those coefficients are independent over the reals since $N\nmid4u$. This **one** complex response restores the rectangle. No density of the remaining spectrum is required.

For the whole strip every frequency of $V$ has order $N$ times a divisor of $r$. Suppose $r=p$ is odd prime. If a primitive $Np$ frequency vanishes on $\eta$, the polynomial with coefficient sequence $\eta_i-\eta_{i+h}$ for $0\le i<h$ is divisible by
\[
                     \Phi_{Np}(X)=\sum_{j=0}^{p-1}(-X^{N/2})^j .
\]
The quotient has degree below $N/2$ or vanishes. Hence the support of the half-difference repeats every $N/2$. Equivalently $V_iV_{i+4}$ has that period. Taking a product over $N/4$ successive steps of four repeats each sign twice, so $V_{i+N}=V_i$. The missing primitive $Np$ frequencies vanish on $V$ as well. This suffices for division on every mode of relevance, including autocorrelation at $h$.

For composite $r=pq$, $p$ odd prime, $q\ge3$, set $P=Np$. Start with $\eta_i=-1$ on $i\bmod N<4$, positive elsewhere. Flip the entries
\[
               4,\quad 4+N,\quad 4+P+h,\quad 4+P+N+h .
\]
The four product constraints still hold and $a_{i+4}=a_i\eta_i$ realizes the data. At a primitive $P$th root the original $N$-periodic term vanishes, and the flips cancel because the shift $P+h$ has phase minus one. The original $V$ is $N$-periodic by the displayed sign relation. Relative to it, $V$ now changes sign on the step-four interval $8,12,\ldots,4+N$ and its translates by $h,P,P+h$, up to a constant sign in the residue class concerned. This follows by following the four changes of the step-four sign and their antipodes. The four Fourier contributions agree, since translation by $h$ also negates the original $V$. Their single-interval value cannot vanish. After the starting phase it is a nonzero sign polynomial of degree $N/4-1$ on a primitive $P/4$ root, of degree $N(p-1)/8$ or greater than the polynomial degree. Hence $V$ survives where length four vanishes. For the representative $n=144$ this destroys the scalar division on an entirely missing autocorrelation strip. The original rectangle still recovers.

This separation returns the earlier Fourier-amplitude question to the physical deletion. One forced mode can recover actual missing addresses while losing the ability to transfer an unrestricted spectrum. Conversely a requirement to reconstruct a complete response function can be too strong for a real list of missing terms. Preserve the earlier length-thirty inverse, length-eight collision, both terminal signs, 544 comparisons, 224 exclusions and the independent 38 to 42 interval. None of the four electronic designs survives losing the required lag pair merely because its formal rectangle now has a reconstruction.
