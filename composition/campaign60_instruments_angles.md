# LX · When a reversed spiral cell completes a folded angle

[Integer instruments](campaign60_instruments.md) · [Earlier square geometry](lvii_pilot/gln/square.md) · [Inherited angular cycles](campaign60_measured_angles.md#a-measured-loss-on-the-actual-square-spiral) · [Forecast](sixty/instruments.md#after-the-angular-support-audit-before-opening-new-wave-results) · [Exact check](sixty/instruments_angles.py) · [Records](../artifacts/campaign60/instruments_angles.json)

The wave test retains the entire part symmetric under reversal inside each half-side residue cell. This changes what a folded-angle reading can lose. At the actual width 30 the two observations together recover **every real field on every side of every ring**, prior to any distributional assumptions. Width 7 already fails at radius 15. There is a complete arithmetic classification of widths, an exact repair at every exception, and a stability bound that comes from the same clock as the dyadic observations.

## The physical observations

Keep radius $r$, side and origin. Number both halves from 1 to $r$, writing $x=r+t$ on the first half and $y=t$ on the second. The [folded angular comparison](lvii_pilot/gln/square.py) gives all class sums. Its nonsingleton classes are the pairs
\[
                        y=f(x)=\frac{rx}{2r-x}
\]
with both endpoints integral. This is the $45^\circ$ comparison. Keep all folded angular moments, equivalently the class sums by a finite Vandermonde inversion. Half-side cells are cut by label modulo a fixed width $m\ge1$. The origin and the different starting residues only rename cells. The reversal in the sorted positions of any cell is
\[
 R(t)=t+m k(t),\qquad
 k(t)=\lfloor(r-t)/m\rfloor-\lfloor(t-1)/m\rfloor .
\]
Observe the mean of the values at $t,R(t)$ for every position. Such readings already determine each cell sum. If cell means were previously removed, apply the result to the centred fields. Recovering a raw field then also requires the removed means.

## Complete joint kernel

For every physical pair with
\[
          x+y<r,\quad m\mid D,\quad D=r-x-y,\quad
          bm<y<x<(b+1)m\ \text{for some }b\ge0
\]
there is one undetected direction
\[
   [L,x]-[R,y]-[L,r-y]+[R,r-x].
\]
Here $L,R$ inside brackets denote halves. These directions form a basis, with **different left cells and different right cells**.

To prove this, any undetected field vanishes off the pairs. The two values on a pair are opposites. The nonzero support on either half must be preserved by reversal with opposite values. The sum of $k$ over either support is zero because $R$ permutes it. But $x\ge y$ and $k$ is nonincreasing, so $k(x)\le k(y)$ on each occupied pair. Equality of the sums forces equality **on each pair**.

Group the occupied pairs by this common shift $k$. The two endpoint lists in a group are matched in increasing order because $f$ is increasing. Reversal sends both lists by the same translation $km$ to the corresponding lists for $-k$, preserving their order. Hence the translated points are matched again. A zero shift would force a zero value. Starting on the member with positive shift, the identity $f(x+km)=f(x)+km$ gives $km=r-x-y$. The other member is exactly $(r-y,r-x)$. Conversely for $m\mid D$ these complements are the reversals precisely when
\[
 \lfloor(x-1)/m\rfloor=\lfloor y/m\rfloor,\qquad
 \lfloor(y-1)/m\rfloor=\lfloor x/m\rfloor .
\]
That is the stated strict interior condition. For a fixed left cell, the sum $x+R(x)=r+x-y$ is fixed, hence so is $x-y$. At a fixed positive gap the pair equation is a quadratic with just the two complementary roots. The same argument applies on the right. Every displayed direction therefore passes through its own two cells. This proves independence as well as completeness.

**Two concrete repairs.** Release one addressed left site per exceptional direction. Alternatively disclose the first linear moment on the affected left cells. It reads $-D$ on that direction and zero on all the others. Both prices equal the kernel dimension and are sharp among exact linear readings. This explains why adding the linear trend to the even observation removes *every* exception. By contrast a linear position moment pooled across the two halves reads zero, even on a single exception. A pooled quadratic moment in the two local half coordinates reads $-2D(x-y)$.

## Exactly which widths always work

For a width given by prime marks with repetitions, the following are equivalent.

* The joint data recover every real field at every radius.
* Each mark is either two or an odd prime for which two is a quadratic nonresidue.

The empty width product one satisfies the criterion. For an exception the identity
\[
                  D(2y-x)=x^2-2y^2
\]
forces both coordinates to be multiples of each odd nonresidue mark dividing the width. When two divides the width, first $x$ is even. The left side is then a multiple of four, so $y$ is even as well. In either case divide $x,y,r,D,m$ by this mark, preserving the strict interior test and the pair equation. Iterating reaches width one if all marks meet the criterion, which is impossible for a strict interior pair.

Conversely, at an odd prime mark $q$ for which two is a square, take $1\le t\le(q-1)/2$ with $2t^2\equiv1\bmod q$. Then
\[
         x=2t+1,\qquad y=t+1,\qquad r=xy,\qquad D=2t^2-1 .
\]
Here $x<q$ since equality would imply $2t^2\equiv1/2\bmod q$. We have $2y-x=1$, $D>0$ and $q\mid D$. This is an exception at width $q$. Scale all coordinates and $r$ by $m/q$ to give one at width $m$.

For $m=7$ the two pairs are $(5,3),(12,10)$ at $r=15$. At 30 the marks 2, 3 and 5 all allow cancellation in the proof. Thus my initial prediction of an exceptional small radius for the actual wheel failed. The arithmetic result is about the intervening measurement, independently of whether primes, cumulative jumps or arbitrary data occupy the sites.

**Finite upper radius at fixed width.** Let $g=x-y$ and $a=2y-x$. At an exceptional pair, $1\le g\le m-2$ and $r=a+3g+2g^2/a$. The first and last terms are positive integers of product $2g^2$. Their sum is at most $1+2g^2$. This gives the uniform bound $r\le 2(m-2)^2+3(m-2)+1$ when $m\ge3$. The [check](../artifacts/campaign60/instruments_angles.json) uses the signed equations on actual pairs, independently of the classification. Through radius 300 at widths 1 through 40 it finds exceptions exactly at 7, 14, 17, 21, 23, 28, 31, 34 and 35. Width 30 was separately checked through radius 1,770, extending beyond the general bound.

## How large is the exact inverse on the missing directions?

Keep angular class sums exact. Errors on reversal means are bounded by one in absolute value. Let all real fields be legal, with no supplied centring constraints in this price. Collapse each angular pair to one scalar, since the error at the other endpoint is its negative. An endpoint fixed by reversal bounds its scalar by one. An endpoint whose reversal has a known unpaired value bounds it by two. A reversal joining distinct pairs bounds the sum of their scalars in absolute value by two.

These last relations are edges of two matchings, one per half. Give edges length two and boundary nodes initial distances one or two according to the preceding rules. A precise additional site has distance zero. After repairing each free cycle once, the worst amplification is exactly the **largest distance to the nearest boundary**. Propagating the inequalities gives the upper bound. Colour each component alternately and put its signed distances on the nodes. This attains the upper bound because adjacent distances differ by at most two and every cycle has even length. Equivalently, two opposite such fields can produce zero observed means under the allowed errors. Using the nearest boundary along a path attains the same minimax price for decoding with noise.

At width 30 the maximum over radii 1 to 1,770 is four. The exceptions to price two are 1 to 30 with price one and the four radii 60, 90, 180 and 1,080 with prices 4, 3, 4 and 4. At $r=180$ the pair $(120,90)$ has a reversal edge to each of $(90,60)$ and $(144,120)$. Its distance is four. At the width-seven example releasing position 5 of the left half repairs the ambiguity and gives overall price two.

**A logarithmic large-radius bound.** Write $H(t)=\log(t/(r-t))$ on the interior. Then $H(f(t))=H(t)-\log2$. A reversal gives $H(Rt)=-H(t)+\epsilon$, with $|\epsilon|\le\log(9/7)$ whenever $t,r-t\ge8m$, since $|Rt-(r-t)|\le m$. For $r>2(8m)^2+3(8m)+1$ every nonterminal pair has gap greater than $8m$ by the same gap estimate. Its coordinates and their distances from $r$ exceed $8m$ because $y=g+a$ and $r-x=g+2g^2/a$. The terminal $(r,r)$ is isolated since its reversals lie within the first $m$ positions.

Follow a path beginning with a right reversal, then a left reversal. On the left coordinates one such double step is $R f^{-1} R f$. It decreases $H$ by at least $2\log2-2\log(9/7)>\log2$. Choose the direction or discard the first edge so the first reversal is on the right. Since $|H|\le\log(r-1)$, a path has at most $4\log_2(r-1)+2$ nodes. The worst inverse price is at most one more than that. This is an upper bound and leaves the sharp growth open. The change to odds coordinates produces the same shift of $\log2$ at **every** pair. Reversal makes the direction of that shift matter.

## What happens at the held-out addresses

The [seven-ring fields](campaign60_instruments_waves.md) use the same positions. Entries count one side across the seven radii. All four sides have the same counts. With odd-only fields at origin two there are no folded pairs in these bands.

| Centre | Folded pairs, all | Earlier hidden dimensions, all | Folded pairs, odd at origin one | Earlier hidden dimensions, odd at origin one |
|---:|---:|---:|---:|---:|
| 10,980 | 25 | 4 | 13 | 3 |
| 12,060 | 21 | 2 | 11 | 2 |
| 12,780 | 25 | 4 | 15 | 4 |
| 13,140 | 21 | 2 | 11 | 2 |

The earlier dimensions are after removing cell means alone. Every joint dimension with the even data is zero. In fact no distinct pair nodes are linked by a reversal on these four bands, and the all-label inverse prices are two.

There is a related distinction between *intersection* and *projection*. Take the [two inherited angular cycles](campaign60_measured_angles.md) on $r=180k$, $k\ge2$. Each half-cell has $M=6k$ positions. On the left, the first cycle occupies indices $3k,4k$ with weights $+1,-1$ and the second $3k,6k$ with the same weights. On the right these are $2k,3k$ and $2k,6k$ with opposite weights. All lie at indices zero modulo $k$, and the reversed supports lie at indices one. Thus passing to the reversal-odd projection halves the Gram matrix. The two centred first moments across the two cells are the rows of
\[
                      k\begin{pmatrix}-1&1\\-3&4\end{pmatrix}.
\]
After also removing both linear trends the exact Gram becomes
\[
  \begin{pmatrix}2&1\\1&2\end{pmatrix}-
  \frac{k^2}{M(M^2-1)/12}
  \begin{pmatrix}2&7\\7&25\end{pmatrix}.
\]
It is positive definite for all $k\ge2$. The scalar multiplier decreases from $4/143$ and the matrix at $k=2$ has positive first minor and determinant. Direct doubled-coordinate projections verify it at the four actual scales, avoiding rounding a half-integral cell moment. Both independent directions still project into the new test space. **No** nonzero angular ambiguity lies wholly inside it. Consequently a signed gain in that space and the amount of signal lost by folding can behave differently even at the same sites.
