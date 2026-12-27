# One message between endpoint observers

[Prediction](fiftyfive/disclosure_plan.md) · [Signed recipes and supports](campaign54_phase.md) · [Price tests](fiftyfive/onecomparison.py) · [Grids and thresholds](../artifacts/campaign55/onecomparison.json)

Use the original six margin ranges. Buy the sites before endpoint disclosure and adapt only magnitudes afterwards. Compare simultaneous reports to the installer with a single message from the first observer to the second, followed by the second observer instructing the installer. Both alphabets are charged. The second message needs at most one bit. We give both alphabet sizes, so a fixed-width bit tariff can use ceilings of the corresponding logarithms.

In [ranges I, II, III, V and VI](campaign54_phase.md#six-ranges-of-loss) the exact choice only needs one endpoint. Let that observer send the decision directly. The old disjoint support tests rule out zero messages when both incompatible choices occur, including the prescribed equality convention in III, V and VI. The new opportunity is **IV and the two-site comparison**. Put
$$
     x=e,\qquad
     y=f+m-D\quad\text{in IV},\qquad y=f+H_0-m\quad\text{for two sites}.
$$
The regret of choosing the wrong sign is $|x-y|$. The old strict-side disjointness proof allows reduction to these two choices even if more installations are offered. At equality either works. The panel checks all twelve original recipe indices against the archived exact support sets.

## Intervals

Let $x\in[a,b]$ and $y\in[c,d]$. With $M$ messages from $x$ to $y$ the minimum worst regret is
$$
 \min\left\{
 \frac{b-a}{2M},\quad
 \frac{(b-c)_+}{2M-1},\quad
 \frac{(d-a)_+}{2M-1},\quad
 \frac{d-c}{2M-2}
 \right\},
$$
dropping the last term at $M=1$. At equal width ten and coincident origins this is $5/M$. It equals the simultaneous price with alphabet sizes $M,M+1$. The second observer needs only to send the winning sign. In particular with $M=2$ this gives $5/2$, improving the $10/3$ from two simultaneous binary reports at the same bit charge.

To prove this fix a proposed tolerance $r$. Replace each first-message class by its interval hull. It admits a sign choice at every $y$ exactly when the open interval $(u+r,v-r)$ misses $[c,d]$, where $[u,v]$ is the hull. Thus from left endpoint $u$ one can reach the larger of $u+2r$ and $c+r$, or finish immediately if $u\ge d-r$. Each option is clipped at $b$. Advancing greedily cannot spoil later steps since the attainable end is nondecreasing. After $M$ ordinary advances the reach is $\max(a+2Mr,c+(2M-1)r)$. Alternatively finish by reaching $d-r$ in $M-1$ advances. The four resulting inequalities give the formula, including touching boundaries. Reversing the observers interchanges the intervals.

## All uniform grids with a bounded shift

Measure regret and shift in grid spacings. The readings are $i$ and $j+\delta$ with $0\le i,j<n$ integral. The shift is fixed but unknown in $[\ell,u]\subseteq[-1,1]$ until after installation. The public margin can be absorbed into the nominal shift by the two substitutions above. Uncertainty can also come from the second location. For instance at the central margin use eleven locations spaced by $5/6$ starting at $5/6$ and a second-endpoint displacement of up to one spacing in either direction. All actual endpoints stay in the allowed square. The actual values are available when magnitudes are set.

At tolerance $r\ge0$ put
$$
 A=\lfloor r+\ell\rfloor,\quad B=\lfloor r-u\rfloor,\qquad W=A+B+2.
$$
Both integers are at least $-1$. When $W=0$ a diagonal pair already has no acceptable sign. Otherwise let
$$
 q=\lceil n/W\rceil,\qquad t=n-(q-1)W,\qquad
 p=q+[t>1+\max(A,B)] .
$$

* One internal report requires exactly $q$ labels. The installer then receives a bit unless $p=q=1$, when the sign is constant.
* Simultaneous reports have minimal sizes $(q,p)$ and the reverse. If comparing products of alphabet sizes, the internal report strictly saves exactly when $p>2$. With fixed-width binary books the same criterion follows by charging $\lceil\log_2 q\rceil$ plus one versus $\lceil\log_2 q\rceil+\lceil\log_2 p\rceil$ in the nonconstant case.
* These are exact perturbation intervals. The result with given $A,B$ holds where $A\le r+\ell<A+1$ and $B\le r-u<B+1$. Equivalently for centre $z$ and half-width $g$ substitute $\ell=z-g,u=z+g$. Threshold equalities are retained. For a known aligned grid at zero tolerance $W=2$. For a fixed strictly interlacing shift at zero tolerance $W=1$.

Indeed, on a rectangle of index hulls $[i,k],[j,l]$, one of the two decisions works throughout iff
$$k-j\le A\quad\text{or}\quad l-i\le B.$$
For a first-message class $[i,k]$ the forbidding second indices are precisely those in $[i+B+1,k-A-1]$. If nonempty this interval meets the grid because $A,B\ge-1$. Thus a class can contain at most $W$ consecutive indices, and blocks of that size attain the bound. The same applies to the other observer.

For simultaneous reports, cover each index line by the class hulls and trim into ordered intervals. At the two earliest remaining classes one side can be removed against every later opposite class by the same inequality. Compress consecutive removals of the same side. Starting with the first line, its first block has length at most $A+1$, the opposite block can then reach at most $W$ positions from the start, and each following pair extends these bounds by $W$. Starting on the other side interchanges $A,B$. With $q$ classes each, one must finish while at least one opposite class remains. Hence $n\le(q-1)W+1+\max(A,B)$. Alternating maximal extensions beginning on the longer side attain this bound. With one extra class on either side the other can finish at $qW$ by starting on the side with the extra class. Skip a zero-length first step if necessary.

If the second observer sees the true shift before the sign is bought, replace $W$ for the **internal report** by
$$
                       \max(W,\lfloor 2r\rfloor+1).
$$
A separating value must now lie strictly between $i+r$ and $k-r$. This requires both a span larger than $2r$ and one of the formerly forbidding indices whose possible shifted values meet that interval. The latter is exactly the same integer condition used above.

### A disclosure reversal

Take $n=11$ and $\delta\in[-1/4,1/4]$. Hidden uncertainty precludes tolerance below $1/4$. The prices then change as follows.

| Tolerance, left endpoint included | Simultaneous | Internal then final |
| --- | --- | --- |
| $[1/4,5/4)$ | $6,6$ | $6,2$ |
| $[5/4,9/4)$ | $3,4$ | $3,2$ |
| $[9/4,13/4)$ | $2,3$ | $2,2$ |
| $[13/4,21/4)$ | $2,2$ | $2,2$ |
| $[21/4,41/4)$ | $1,2$ | $1,2$ |
| $[41/4,\infty)$ | $1,1$ | $1,1$ |

At tolerance one disclosing the shift only to the second observer reduces the first alphabet from six to four. On the strictly interlaced uncertainty interval $[1/4,3/4]$, hidden uncertainty allows exact comparison, but each side starts with eleven labels under simultaneous disclosure. Internal disclosure first saves at zero tolerance and ceases to save at $11/4$.

The [enumeration](fiftyfive/onecomparison.py) compares arbitrary partitions through six grid points for every pair of integer thresholds from $-1$ through $n-1$, checks visible-shift partitions through five points and matches 3,087 continuum prices to the earlier two-alphabet formula. The archive reports first tolerance, two simultaneous alphabet sizes, internal product price, then first alphabet with early shift disclosure. The uncertainty family fixes the shift over the comparison and does not assume calibration samples. A sequential extension could use paid earlier comparisons to restrict that same shift. In reverse it would test whether the [bank-disclosure premium](campaign55_latebank.md) persists when an early observation only restricts the possible bank.
