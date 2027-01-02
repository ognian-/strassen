# LXVI · Prices before and after the missing column

[Forecast](campaign66_horizons_predictions.md) · [Earlier formulas and definitions](campaign65_horizons_delay.md) · [Construction](sixtysix/horizons_delay.py) · [Actual signed words and exact remainders](../artifacts/campaign66/horizons_delay.json)

## Three menus without a marker

At odd target $2m-1$ and the earliest hidden-loss prefix $3m+1$, the optimal suffix under either convention satisfies
\[
              2m-2\le s\le 2m+4.
\]
The interval has width **six** for every $m$. The old upper was $2m+16$. The exact earliest even-target result, both clean distance-six exceptions and the old one-bit exception are unchanged.

For the lower end use the [ordinary variation bound](campaign63_horizons_delay.md#lower-bounds-and-the-last-single-bit) with distance $2m$, required before deleting a common differing bit. Equality at $2m-3$ would force each prefix column to split the twelve rows six against six, every cross prefix distance to be $2m$ and all within-menu full distances to be $2m$. In this case two different consecutive prefix columns exchange at least two rows in opposite directions. Deleting the earlier bit on one and the later bit on the other loses two disagreements. For rows in different groups apply this at the prefix, otherwise at the end. Thus the prefix is constant in time, impossible with three menus.

For the upper end retain the [three movable intervals](campaign65_horizons_delay.md#a-movable-interval-on-each-of-three-groups), also at the later even deadline $3m+3$. Use $e=0$ at target $2m-1$ and $e=1$ at target $2m$ with $m\ge2$. Put $r=\lfloor(m+1+e)/2\rfloor$, $t=m+1+e-r$, $h=r-1-e$. In interval lengths $2r,m-1,2t$ the menus respectively take the forms
\[
 ([r],0,0),\qquad(1,1,[t]),\qquad(0,[h],1).
\]
Brackets allow arbitrary weight-$j$ strings in the given interval. Cross protection follows by weight difference and disjoint ordered supports as before.

Write $a_i=\lfloor(h+i)/3\rfloor$ for $i=0,1,2$. Inside each variable interval take masks $3,5,9,12,10,6$ on the four charts, repeating the lengths $a_0,a_1,a_2$ twice in that order. Fill the remainder with fixed bits to meet the weight. Use ones then zeros on the second menu and zeros then ones elsewhere. At least one fixed column follows the six blocks before the seam. For final fixed mask 0 use suffix masks $5,3,6$, and for 15 use $3,10,9$. Type $i$, counting a mask and its complement together, gets length $m+1+e-2a_i$.

Every within-menu pair differs on exactly $2(m+1+e)$ full positions. It loses at most three even when an endpoint of the shift is on each side of the seam. This finite check is independent of the run lengths. For an ordered pair, initialize $g=0$. On a column with bits $a,b$ test $g+[a\ne b]\le3$, then update $g\gets\max(0,g+(2[a\ne b]-1)[a\ne a'])$ at the next bit $a'$ of the first row. This is the earlier two-endpoint formula. Repeated equal columns leave $g$ unchanged. Initial fixed bits do nothing and changes between fixed bits cannot increase $g$. For nonempty blocks it suffices to check
`3 5 9 12 10 6 0 5 3 6` and `3 5 9 12 10 6 15 3 10 9` on all twelve ordered pairs, both with maximum three. With zero blocks the archive checks $m$ through ten directly, starting at two for $e=1$. The bill is $3(m+1+e)-2h$. The same substitution in the [later-date proof](campaign65_horizons_delay.md#every-later-date-with-the-same-absolute-error-bound) gives $L+47$ in place of $L+55$ at every later date. Indeed the additive cost above $2m'$ is at most nine, $x-2j\le12$ unless $m'\le4$, and $L\ge2m-3(x+1)$. In the odd case this gives 44 and in the even case $L\ge2m-1-3x$ gives 46.

The preceding bill is already $2m+4$ for $e=0$ and odd $m$. To save the last position at even $m=2k$ and $e=0$ change the ordering as follows.

* On menus one and two use masks $10,12,5,3$ on lengths $k-1,1,k-1,1$ respectively. At $k=1$ use $3,12$ instead. Fill the second menu's two remaining variable positions with one and zero. The suffix is $3,10,9$ on lengths $m-1,3,m+1$ plus a final zero. At $k=1$ use $12,5,9$ with the same lengths plus the final zero. Total lengths per balanced type are all $m+1$. The ordered-pair recurrence has maximum three.
* On menu three use $3,12$, each for $k-1$, followed by one fixed zero. The fixed ones in its last interval give the intermediate sequence $0,15$ before the suffix. Finish with $3,5,9$ on lengths $2,m+1,m+1$. The total balanced lengths are now $m,m+1,m+1$. The same recurrence has maximum **two** on $3,12,0,15,3,5,9$. This compensates exactly for the smaller ordinary distance. The $k=1$ case is checked directly.

Thus giving the middle strip fewer distinct cuts improves protection **across** the unseen seam.

## Five clean menus stabilize by 108

In the [clean five-menu price law](campaign65_horizons_delay.md#five-menus-stabilize-by-169), the least stable distance now belongs to **[11,108]**. The previously missing distance 107 at prefix 204 with one suffix position remains open. This improves the early side without changing the later trade.

Replace an entire signed star **one group at a time**. Use the ordered groups
\[
   (1,3,2,4,0),\quad(0,2,3,4,1),\quad(0,1,4,3,2),\quad
   (0,1,2,4,3),\quad(0,2,1,3,4).
\]
The last entry is the centre. On each inactive group of this list take 18 leaf columns, three copies for each chart type and opposite sign, reading that chart sign at the centre, plus at the first and third entries and minus at the others. Upon activation replace those 18 columns with the first 25 columns of the [earlier singleton seed](campaign64_horizons_delay.md#a-singleton-seed-for-the-early-side) in that group's ordering. Its four arms read the singleton portion and the central corrections only.

At each replacement every cross distance increases by four. Indeed the old signed inner product for the centre against any arm is zero, and between arms is $18$ for same sign or $-18$ for opposite signs. The replacement gives respectively $-1,17,-19$. The length increases by seven. The five partitions initially use the five arrangements giving initial distance 54, also checked directly in the archive. Thus with $j$ centres active, $m=27+2j$ and $Y=j$. The three squared contrast lengths contributed at an inactive centre are $6,6,6$, at an active centre $11,5,5$ and at each arm of an active centre $1,1,1$. All other contributions are zero. Complete each contrast length to $m$ by balanced suffix columns, using the same total length $63+3j$ in every group. The resulting prices attain the bound. The replay uses the first $j$ centres and checks all 190 pair distances. For each of the earlier uncovered deadlines try this seed with the same $Y$, then add arbitrary distance-six earliest seeds. Puncture the prefix once for odd distance under the previous rule, keeping the single-bit case separate. The remaining cases are listed in the archive.

## A bank of at most twice the odd part minus one repairs the strip

Use the [previous signed lag problem](campaign65_horizons_delay.md#every-antipodal-rectangle-is-recovered-even-when-a-spectral-strip-fails) with $n=Nr$, $N\ge16$ a power of two and $r$ odd. The earlier single Fourier observation still settles the physical rectangular deletion with either orientation. For an entire absent half-length autocorrelation strip at negative terminal, allow the mixed correlations with a purchased list of anchors as in the length-four division. **It suffices to buy the lengths $s,2s,\ldots,(2r-1)s$ with $s=N/4$.** All are multiples of four strictly below $h=n/2$. This works for composite $r$ as well. The other supports and electronic prices stay as in the earlier tests, including 30, 8, 544 comparisons, 224 exclusions and the independent 38–42 interval.

At a frequency $\omega$ supporting $M_h$, its order is $Nq$ with $q\mid r$ since $M_h$ changes sign at the antipode. Then $\lambda=\omega^s$ has order $4q$, and the extension from $\mathbf Q(\lambda)$ to $\mathbf Q(\omega)$ has degree $s$ by the cyclotomic degrees. The powers $1,\ldots,\omega^{s-1}$ are independent. If the measured length $st$ has zero coefficient, the same is true separately in each stride stream $b_j=a_{i+sj}$ of antiperiod $m=4r$. Its coefficient is
\[
                       F_t=\sum_{j=0}^{m-1}b_jb_{j+t}\lambda^j.
\]
By signed reversal $F_{m-t}=-\lambda^t F_t$ and $F_0=0$. If all the anchors vanish, choose a stream with $P=F_{m/2}\ne0$. All its other coefficients vanish.

Put $B(z)=\sum_{j=0}^{m-1} b_j z^j$. For $z^m=-1$ antiperiodicity gives
\[
              B(z)B(\lambda/z)=\sum_{t=0}^{m-1}F_t z^t=P z^{m/2}.
\]
In particular these values are nonzero. Evaluate at $\lambda z$ and divide by the complex conjugate at $z$, using $\lambda^{m/2}=-1$ and $z^{-m/2}=-z^{m/2}$. This gives $B(\lambda z)=(P/\bar P)B(z/\lambda)$. Since both sides have degree below $m$, the equality is polynomial. The constant term gives $P/\bar P=1$ and the linear one gives $\lambda^2=1$, impossible. Thus some anchor has a nonzero coefficient at each required frequency. The earlier correlation product identity now applies mode by mode. The code constructs the four earlier counterexamples and records precisely which of these new anchors survive on their missing primitive modes.

This comparison returns to the [supported coefficient problem](campaign66_horizons.md). A single retained direction can recover a particular pair of missing addresses. To lift the entire unknown response one needs simultaneous support on every relevant component. Conversely the stride proof tests that stronger requirement with actual signed streams, where insisting on an arbitrary Fourier table would permit a spurious isolated impulse.
