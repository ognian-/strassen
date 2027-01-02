# A fractional turn determines the whole angular menu problem

[Forecast](campaign66_aperturewidth_forecast.md) · [Earlier cyclic brackets](campaign65_angles.md#change-the-width-without-changing-the-rays) · [Rational frames](sixtysix/aperturewidth.py) · [Measured cases](../artifacts/campaign66/aperturewidth.json) · [Checks](../test_composition66_aperturewidth.py)

**On 601 regular stations with a failure width of 2½ spacings, the independent 300-channel problem costs exactly the same as the original 300-station problem.** A common angle instead costs 601 settings. For a fixed 1,200 stations and width four, even the side from which a rational frame approaches the regular one matters. The common-angle price then changes from 301 to 901 on just one side.

## Recover a smaller physical cycle

Disclose $s$ station names. In the first problem select one installed angle that fits all $s$. In the second, select **one index** of an installed list of angle vectors. Its $s$ coordinates must fit the respective names. Use the same names and forbidden width in each coordinate. Every station forbids an open arc of one fixed width $w$ about its mark on the projective circle. The marks can be irregular. If an angle never fails it settles both tasks with one entry. Otherwise take $0<w<\pi$ and number the distinct marks cyclically.

Relative to an angle, its failed marks lie in an open window of width $w$. Slide the left endpoint back to the last mark at or before it. This can only drop failures. Thus it suffices to retain the $n$ settings with the window starting at a mark. On integer lifts, setting $i$ fails at
$$
          i+1,\ldots,F(i),\qquad
          F(i)=\max\{j:x_j<x_i+w\},\qquad x_{j+n}=x_j+\pi.
$$
Here $i<F(i)<i+n$, $F$ is nondecreasing and $F(i+n)=F(i)+n$. Start anywhere and iterate to a periodic orbit modulo $n$. Sort **its** lifts $a_j$ in increasing order with $a_{j+p}=a_j+n$. On the orbit $F$ acts bijectively and preserves order, so
$$
                     F(a_j)=a_{j+b},\qquad T=p/b.
$$
There is just one cycle on these $p$ names, hence $b,p$ are coprime. The orbit makes $b$ turns.

This gives a two-way reduction to **$p$ names, each setting failing a cyclic run of $b$**.

* Use only settings $a_j$. Every station in $(a_{i-1},a_i]$ has the same response as station $a_i$. Each setting fails exactly $b$ consecutive such classes.
* Conversely restrict the adversary to the names $a_i$. Any setting dominated by setting $v$ with $a_j≤v<a_{j+1}$ fails at least at $a_{j+1},\ldots,a_{j+b}$ by monotonicity. Replace it by $a_j$ on this restricted test.

Both reductions apply to all requests at once, independently in each coordinate if desired. Neither requires that the solver recover the former angle. The fraction is intrinsic. Give each of the $p$ retained settings mass $1/b$. Each station hits mass one. Giving each retained station the same mass charges at least one to each possible setting. By double counting these are optimal fractional packing and covering certificates. Any other orbit gives the same reduced fraction.

## Which integer controls the price?

Write $C(T,s)$ for the common-angle minimum. The [single-clock argument](campaign65_aperture.md#exactly-one-uncertain-name-in-the-list) now gives
$$
 C(T,s)=
 \begin{cases}
 1+s\lceil1/(T-s)\rceil,& s<T,\\
 \infty,&s≥T.
 \end{cases}
$$
In the reduced cycle each request attacks $b$ consecutive setting labels. For a successful common list start at any of its distinct selected labels $y$ and advance to its first selected successor at least $b$ positions later, cyclically lifted. Iterating $s$ times must advance strictly less than $p$, or greedy targeting covers the list. On an orbit of $h$ labels and winding $d$ this gives $bh≤dp$ and $sd<h$. Thus $d≥1/(T-s)$ and $h≥sd+1$. Conversely take $d=\lceil1/(T-s)\rceil$, $h=sd+1$ and the labels $\lfloor jp/h\rfloor$. Each request hits at most $\lceil bh/p\rceil≤d$ entries.

For synchronized independent channels let $P(T,s)$ be the price. Write $M_m(s)$ for the earlier one-failure model with $m$ names and $s$ independent channels. Put $m=\lfloor T\rfloor≥2$. Then
$$
 \boxed{\min\{M_m(s), C(T,m)\}≤P(T,s)≤M_m(s).}
$$
The upper construction assigns each of the $m$ names a disjoint run of $b$ consecutive failures. Unused stations kill nothing. For the lower bound suppose a physical installation has fewer than $C(T,m)$ entries. Look at **one coordinate at a time**. By the definition of the common-angle price, some $m$ names hit every angle installed there. Assign each entry to one such name hitting it. These are the ordinary one-failure blocks. A covering attack choosing one block per coordinate would be an actual physical attack. Thus this same installation size must also suffice in the ordinary problem. When $T$ is integral this proves equality for every $s$.

For a nonintegral $T$, $C(T,m)≥2m+1$. At $s=m$ the product of menus for $m-1$ and one channels gives $M_m(m)≤2m$. Thus **the diagonal price is exactly $M_m(m)$, for every remainder**, and at smaller $s$ the price is $s+1$. In particular the $k$-run diagonal for $n$ regular names is at $m=\lfloor n/k\rfloor$ even when $k$ does not divide $n$. A direct count of distinguished stations on the whole circle would have rounded up. It is the number of stations needed on the installed list that matters.

At $m=300$ the same conclusion holds for 301 and 302 channels. Keep 298 common singletons. Give the remaining 303 entries binary choices in each column. Every $t=s-298$ columns must exhibit all $2^t$ patterns to defeat the remaining $t$ requests. As in the [earlier random construction](campaign65_angles.md#one-more-channel-changes-the-leading-constant), draw $2s$ columns. The expected number of missing patterns is
$$
 2^t\binom{2s}t(1-2^{-t})^{303}<s
$$
for both counts, checked by integer powers. Delete one column of each defective set. This gives $M_{300}(s)≤601$ as required. More generally the same argument with $m-2$ common singletons works for $s=m+r$ with $0≤r≤(1-\eta)\log_2 m$ at any fixed $0<\eta<1$ and sufficiently large $m$. The logarithm of the prefactor is $O((\log m)^2)$ while the miss exponent from $m+3$ binary rows is at most $-m^\eta/4$.

The opposite conclusion holds at sufficiently many channels for each fixed noninteger $T$. A setting vector accepts fraction $(1-1/T)^s$ of all requests in the reduced cycle. Conversely, sample independent uniform vectors in that cycle. With $\rho=T/(T-1)$,
$$
 \rho^s≤P(T,s)≤\lceil(1+s\log p)\rho^s\rceil,
$$
by counting missed requests. Thus $P(T,s)$ eventually lies **strictly between** $M_{m+1}(s)$ and $M_m(s)$ since their exponential bases are strictly ordered. This leaves an intermediate finite transition to locate. One cannot extend the diagonal rounding rule to all channel counts.

## Vary the width and transport independently

Use the [actual 13,37 shells](campaign64_angles.md#a-single-small-missing-interval) and weights $1/4,5/8$. The forbidden width is $2a-4\epsilon$ there. Every width in the table is less than $1/40$ radians, certified below $2a-\pi/2$ by the negative cosine test on $2a$. Thus every comparison stays inside the single missing interval regime. Keep the [measured sector, trace and heat](campaign64_aperture.md#three-stations-the-same-two-shells-one-zero) and only move the external quaternion calibration.

Let $\Theta=\pi/n$ and repeat one step $\theta$, close to $\Theta$, for stations zero through $n-1$. The last gap is $\theta+\Delta$ where $\Delta=\pi-n\theta$. Use exact equal spacing, or either of
$$
 N=64n^2,\quad A=\operatorname{round}(N\pi/(2n))\pm1,
 \quad Q=(N+iA)/\sqrt{N^2+A^2},
 \quad \theta=2\arctan(A/N).
$$
These are rational rotations on the marked plane by conjugation. The [checks](sixtysix/aperturewidth.py) use alternating rational bounds on both arctangents in the Machin identity for $\pi$ and on $\theta/2$. For the listed scans the signs are as prescribed and $|\theta-\Theta|<1/(8n^2)$. The scan closes by a separate inverse as in LXV. Requiring the very same rational increment across that last seam is a different physical constraint.

At width $(k-1/2)\Theta$ the failure length is $k-1$ after sliding. At $(k+1/2)\Theta$ it is $k$, in all three frames. Any span error is less than $1/(8n)$, using the complementary run if necessary. At **exact width** $k\Theta$ with $2≤k<n-1$ the following results hold under this error bound.

* For $\theta=\Theta$ take $T=n/(k-1)$ because the far endpoint is excluded.
* For $\theta>\Theta$ the $k$-step span is shorter than the width precisely when crossing the seam. After dropping the redundant window starting at station $n-1$, every crossing run contains both $n-1$ and zero. Identify those two names. The runs are exactly all length $k-1$ runs on $n-1$ names, so $T=(n-1)/(k-1)$.
* For $\theta<\Theta$ the $k$-step span is longer than the width precisely when crossing the seam. Insert one dummy station in that gap, giving $D=n+1$ positions. Use length $k$ runs with the dummy deleted. Windows after real stations give exactly the physical failures. The window after the dummy would be dominated by the one after its predecessor. In these coordinates the successor jumps by $k$, except that a jump landing on the dummy stops at its predecessor. If $\gcd(D,k)>1$, choose a residue class avoiding the dummy to get $T=D/k$. Otherwise start at the predecessor. At the first $u>0$ with $uk\equiv1\pmod D$, the walk returns to its start instead of visiting the dummy. Thus $uk=dD+1$ with $1≤d<k$ and $T=u/d$, where $dD\equiv-1\pmod k$.

Each cell below shows $T$ and the common-angle menu size for 300 disclosed names. The synchronized price is exactly the corresponding $M_{\lfloor T\rfloor}(300)$ in every cell. The half-width columns work for all three transports.

| $n,k$ | $k-1/2$ | $k$, smaller step | $k$, equal | $k$, larger | $k+1/2$ |
|---|---|---|---|---|---|
| 598, 2 | 598 · 301 | 300 · impossible | 598 · 301 | 597 · 301 | 299 · impossible |
| 601, 2 | 601 · 301 | 301 · 301 | 601 · 301 | 600 · 301 | 601/2 · 601 |
| 1200, 4 | 400 · 301 | 901/3 · 901 | 400 · 301 | 1199/3 · 301 | 300 · impossible |
| 1201, 4 | 1201/3 · 301 | 601/2 · 601 | 1201/3 · 301 | 400 · 301 | 1201/4 · 1201 |
| 1202, 4 | 1202/3 · 301 | 301 · 301 | 1202/3 · 301 | 1201/3 · 301 | 601/2 · 601 |
| 1203, 4 | 401 · 301 | 301 · 301 | 401 · 301 | 1202/3 · 301 | 1203/4 · 601 |

For example at 1,201 stations the smaller step with fixed width moves the common price from 301 to 601. Holding that new frame fixed and widening by half a spacing increases it to 1,201 **without further change to the synchronized price**. In each cell with $m=300$ the same [310-entry construction](campaign64_angles.md#a-menu-with-a-small-shared-part) works, and every ordinary lower certificate transfers. At 598 the rightmost cell has integral $T=299$ so the exact reduction holds even with the extra channel. There is no fresh claim here about the final integer optimum for $M_{300}(300)$.

## Returning the test to actual carry measurements

The reduced game is a covering of a product of $p$-cycles by translates of boxes with side length $p-b$. Homogeneous counting predicts the exponential base above. In reverse the [prefix domination theorem](campaign63_sharedangle.md#a-stronger-reduction-and-the-price-of-a-common-choice-on-two-towers) gives actual measurements realizing that geometry when $p$ is an even unit count and $b$ odd.

Take 1,024 binary units modulo 2,048 and require magnitude at least $1/256$ for each signed carry. A prefix centered at $c$ fails exactly at offsets 511,512,513. The checker steps the signed sum through all carries on four translated prefixes. A heterogeneous section might have a more complicated pattern, but prefix domination holds simultaneously for every count. Thus the independent 341-tower price equals the angular price with 1,024 stations and width 3½ spacings, including either rational scan. Both equal $M_{341}(341)$, between 349 and 351 by the [seven-excess obstruction](campaign65_subsets.md) and twelve shared rows. If instead all towers must use the same section at a selected index, the common price is exactly 1,024. Hence a change of decision rights separates two costs on the same physical family with the same threshold. This transfer uses amplitudes and disclosed counts. It makes no phase or shared hidden translation claim.

The [independent tests](../test_composition66_aperturewidth.py) also enumerate all circular gap strings on one and two units for three through seven marks, each nontrivial integer width, and every common menu up to the impossible request count. They test both directions of the orbit reduction on actual failure sets. The special regular spacing is unnecessary for that argument.

## The first strict saving at three independent channels

There is a finite test for when the price can change. In the reduced problem with $T=p/b$, scale the name circle to circumference $T$ with grid spacing $1/b$. A setting fails a half-open interval of length one starting at a grid point. A group can be hit together exactly if the starts can be lifted into a segment of span **strictly below one**. Indeed the last lifted start itself hits all. This half-open convention only encodes the already determined discrete failure sets.

**Period lemma.** For a menu of $L$ entries the synchronized price test depends only on the largest fraction at most $T$ with positive numerator at most $L$. In particular it is monotone as a function of $T$, with larger periods easier. Here the comparison holds for rational periods above one.

Fix one coordinate and retain the cyclic order of its $L$ starts, including repeats. Require all adjacent lifted differences to be nonnegative and all forward distances originally at least one still to be at least one, up to a full turn. This preserves success because every set hit together afterwards could already be hit together. On the $L$ index vertices the corresponding edges impose
$$
      y_j-y_i ≥ c-dT',\qquad c∈\{0,1\},
$$
where $d$ counts passage through the index seam and $T'$ is the proposed period. A full-turn condition gives $T'≥1$. All other edges advance indices strictly on the lift. The constraints are feasible precisely if all directed cycles have nonpositive total weight. Necessity follows by summing and sufficiency by assigning longest path weights from a free starting vertex connected to all indices. Every simple cycle winds positively, so the least required period is a maximum of ratios $\sum c/\sum d$ with numerator at most $L$. For $T'=p'/b'$ these longest path weights are already on the desired grid. Translate and reduce modulo the new period. Apply this argument independently to each coordinate. It proves the lemma, including ties on the grid.

Consequently, for **three** channels one can locate a strict transition completely within the range where the earlier two alphabets disagree,
$$
 P(T,3)=
 \begin{cases}
 8,&2≤T<5/2,\\
 7,&5/2≤T<3 .
 \end{cases}
$$
Indeed four entries are necessary for the two other coordinates. Any three settings in one coordinate include two failures that intersect since $T<3$, and the second coordinate can take the third entry. Therefore after every single-coordinate attack at least four entries must remain. Averaging the fraction left gives $L(1-1/T)≥4$, so $L≥7$. The product of two choices on each coordinate always gives eight.

To exclude seven below $5/2$ it suffices to do so at $7/3$ by the period lemma. At that ratio the average is tight. Every station must hit exactly three of the seven starts in each coordinate. Thus all cyclic sums of three consecutive start multiplicities are three. Stepping by three gives a single orbit modulo seven, so all multiplicities are one. Order the first coordinate as $0,1,\ldots,6$, and translate the remaining two permutations independently to start at zero. Of the 720 possibilities for each, only **four** have every pair of attacks with the first coordinate hitting at most five labels together. Otherwise the remaining coordinate can finish. All sixteen combinations of survivors lose.

At $5/2$ the [calculation](sixtysix/aperturewidth.py) instead found the following seven-entry winner, refuting the attempted extension of the tight-slice obstruction. Columns are menu entries and each row lists starts of length-two failure runs modulo five.

~~~text
0 1 2 2 3 4 4
2 4 0 2 3 1 4
2 4 2 0 3 4 1
~~~

All 125 attacks are checked. Translation of the three rows or replacing attacked starts by the opposite orientation of the same two-run family leaves this test unchanged. The earlier product construction and the period lemma supply the two full ranges. The adjacent ordinary alphabets cost eight and five respectively at this channel count. For the latter, four entries lose by one repeated failure in a coordinate. Five suffice by the three distinct perfect matchings on four entries, with a fifth common singleton.

**Return to the physical instrument.** Use 500 regular or transported stations at width 2½ spacings. In a report of three names let at most one name be wrong by at most $d$ positions in either direction, without identifying it. Give one synchronized index robust to that report. As in the [uncertain name test](campaign65_aperture.md#exactly-one-uncertain-name-in-the-list), failure of even one coordinate defeats the index. Thus each run expands to $2+2d$ names regardless of the fact that at most one shift is possible in the whole report. At $d=99$ this gives $T=5/2$ and seven entries. At **100** the ratio $500/202$ is below $5/2$ and eight are necessary. On 700 stations at $d=149$ the tight $7/3$ test itself occurs. All three are still within the original physical single-arc tolerances. The extra angular width arises only from uncertainty about a disclosed name. No such uncertainty is imposed in the earlier transport table.
