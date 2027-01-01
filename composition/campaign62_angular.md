# When an angular law can be moved into another one

[Unperturbed shells](campaign61_planes.md) · [Thresholds](../artifacts/campaign62/angular.json) · [Exact calculation](sixtytwo/angular.py) · [Independent check](../test_composition62_angular.py)

Use the actual Gaussian and hexagonal rays of norms 13 and 37. Give weight $w$ to the uniform square shell, $1-w$ to the uniform hexagonal shell. Observe the entire angle law. An adversary can move each sample through at most $\epsilon$, randomizing conditional on the original direction. Can different weights, or even different norms, now look identical?

These are the **first** budgets in degrees. The last column gives the two weights attaining the second threshold. A common zero can be unknown. Independent zeroes mean a single unknown offset per entire law, stable over all its draws.

| Competing laws | Common zero | Independent zeroes | Weights in the second test |
|---|---:|---:|---|
| 13, pure endpoints | 9.896091 | 9.896091 | 0 and 1 |
| 13, any different weights | 9.896091 | 8.051057 | 0 and 1/2 |
| 37, pure endpoints | 22.911337 | 15.411337 | 0 and 1 |
| 37, any different weights | 22.911337 | 11.455668 | 1/4 and 5/8 |
| 13 versus 37, arbitrary weights | 5.693555 | 0.923805 | both 1 |

Under a common zero the largest possible change of weight is already feasible at the very first error. Under independent zeroes, testing just the two pure laws would miss **both** earlier failures. Across norms, the optimum switches from two pure hexagonal laws to two pure square laws. The unknown zero can cost more than a factor of six in allowable motion. A mixture collision only requires one pair of witnesses, whereas the lower bounds cover all real weights.

## From continuous motion to incidence

There is a common law exactly when the two original distributions can be coupled at distance at most $2\epsilon$ after the allowed rotation. Condition on the common draw in one direction, and use shortest-arc midpoints in the other. The laws are antipodal. Work modulo a half turn. Every coupling of the projected laws lifts to the full circle by choosing a representative uniformly and the closest lift of its partner.

At each norm there are four square and six hexagonal projective points, with masses $3w$ and $2(1-w)$ in units of $1/12$. Join two points if close enough. A coupling exists exactly when every subset of left points weighs at most its neighbors. This follows by the cut criterion for a flow sending the specified row supplies to the specified column demands along the allowed edges. Consequently 1,023 subsets give half planes in $(w,w')$. Clip the square, the triangle $w\le w'$ or the singleton $(0,1)$ as appropriate. For a strict weight change reject a polygon contained in the diagonal. These tests are exact even on isolated boundary points.

For a common origin, increase the distance in order of decreasing absolute cosine. For a free relative rotation label each possible edge by the angle difference modulo $\pi$. The usable edges are those in a circular interval of length $4\epsilon$ about the rotation. At the minimum both ends can be chosen among the 100 labels, including ties. Try each starting point and the first sufficient endpoint in cyclic order. This removes the continuous laboratory angle without estimating it. Conversely the interval midpoint is a legal rotation, and the cut proof supplies the witness coupling.

All coordinates before normalization are in $\mathbb Z[\sqrt3]$ and have squared length $16p$ on shell $p$. Sorting uses signed cross products. For an archived pair $(a,b)$ the exact threshold is
\[
  \frac12\arccos\frac{a+b\sqrt3}{16\sqrt{pq}}
  \quad\text{or}\quad
  \frac14\arccos\frac{a+b\sqrt3}{256pq}
\]
in radians for a common or independent zero. No decimal participates in the comparison. None of the reported thresholds is a rational multiple of $\pi$. Indeed if $C$ denotes the cosine in either formula, $4C^2$ would be an algebraic integer by the root of unity sum. Its norm in $\mathbb Q(\sqrt3)$ fails to be an integer in every row, even where $b=0$. Thus a finite regular polygon angular budget can approach these first contacts without landing on one.

## Transfer back to the Pascal clock

Use the [calibrated beta readings](campaign61_diagonal.md), with both channels. A literal transfer of the [minimax schedule](campaign62_pi.md) to *increments* on these laws fails completely. All chosen physical heights $2i+1$ are odd. Even the whole staircase then sees zero, at every dimension. The same schedule on a single supplied Gaussian direction can resolve a folded visit at every height. What changed is the averaging step.

Now buy held **prefixes** through odd heights instead. Under the unperturbed shell law, the difference between consecutive odd prefixes isolates a single even harmonic because the odd term vanishes. Prefixes 3, 5 and 7 recover the fourth and sixth moments after beta calibration, hence the norm, mixture and the optimal origin information of LXI. In the reverse direction, height 5 already tests any proposed square weight at known norm. At the collisions above, even every prefix fails together. With only these two moments and positive error we make no full-law guarantee. Even at zero error two unmarked visits still cannot tell a shared unit from independent incidences, since their conditional angular distributions coincide. One must retain the plane or another joint mark to ask that question.

## At the first error the price jumps from zero bits to unbounded

[All feasible polygons](../artifacts/campaign62/law.json) · [Clipping and colouring](sixtytwo/law.py)

Give an adviser only the mixture weight before either rotation or motion is chosen. The receiver later gets the exact law, together with the adviser's message. Require exact recovery of the weight at a fixed known norm. With independent laboratory zeroes, write $x\le y$ for two weights. At the respective **first** collision budgets the complete relation of possible confusion is
\[
 13:\quad 2y\le 1+x,\qquad
 37:\quad 2y\le 1+x,\quad 2y\le5x.
\]
To see this retain every feasible polygon at the optimum instead of one point. There are 38 distinct interval starts in each case. Only six and two respectively admit strict change. Every retained vertex satisfies the inequalities. Conversely one polygon already contains both diagonal endpoints and the third vertex, $(0,1/2)$ or $(1/4,5/8)$. Convexity on that **one** graph supplies the entire triangle. The diagonal is automatic.

All weights in $[0,1/2]$ at 13, or $[1/4,5/8]$ at 37, are pairwise confusable. Therefore even countably many messages cannot work on the continuum. This costs a whole real parameter already at first contact. The adviser may depend only on the weight, so pairwise collisions suffice for the lower bound. We have no need to posit a single observation common to the entire interval.

On the grid $0,1/N,\ldots,1$ the minimum alphabet is **$1+\lfloor N/2\rfloor$ at 13 and $1+\lfloor3N/8\rfloor$ at 37**. Indeed each index $i$ has later neighbors extending to $i+d_i$, where $d_i=\lfloor(N-i)/2\rfloor$ at 13, further capped at $\lfloor3i/2\rfloor$ at 37. The right endpoints are nondecreasing. Thus an index and all its later neighbors form a clique. So do all earlier neighbors of an index together with it. Greedy colouring in increasing order costs exactly $1+\max d_i$ and provides a code, since within a colour the possible laws are disjoint.

For 37 write $N=8q+r$. The continuous maximum is $3N/8$. Add $0,1,2$ respectively to $2q$ when $r$ lies in $0$–$2$, $3$–$5$, $6$–$7$. These indices attain its floor. At 13 take zero. The [tests](../test_composition62_angular.py) check finite prices independently. Under a common zero, at its own later first collision, both pure endpoints already admit the same law. Mixing their realizing movements gives **one law common to all weights**, costing all $N+1$ messages. Below each first contact a single message suffices. So the receiver that is more robust to motion can also lose more information at its own threshold.
