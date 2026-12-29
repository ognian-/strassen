# An odd trace can choose a sign and still charge the wrong map

[Prediction](fiftyseven/phasegraphs.md) · [LVI guard and length convention](campaign56_rayorders.md) · [Moment keys](fiftyseven/raykeys.py) · [Key ledger](../artifacts/campaign57/raykeys.json) · [Physical walks](fiftyseven/raywalk.py) · [Witnesses and prices](../artifacts/campaign57/raywalk.json) · [Longer components](campaign57_rayextension.md) · [New strides](campaign57_strideturns.md)

For a trace $T$ on a balanced switch word at stride seven, put $d_i=[x^i]T-[x^{-i}]T$ for $i>0$ and $M_j=\sum_{i>0}d_i i^j$ for odd $j$. For twelve switches the guard visits one of seven components, so use the LVI normalization $T\mapsto x^{-S}T(x^2)$ where $S$ is the sum of the component's weights. This gives determinant $-1$. The compared history has the reflected component and reciprocal trace.

On all 144 canonical pairs of length 4 through 10, with size public, the **exact third moment** alone identifies the pair. The third and fifth *signs* together leave four classes with inconsistent reversal decisions. At six switches `AABBAB` and `AABBBA` both have negative third and fifth moments. Only the first reverses. On the 3,010 canonical components at twelve, with component address public, $M_3$ gives 218 classes and still decides existence of a reversal. Adding $M_5$ gives 222 classes. Every such class determines the whole vector $d$ on this population.

## A separation at all integer specializations

On component zero use the two physical histories
\[
          A=\text{AABAABBABABB},\qquad B=\text{AABABAABBBBA}.
\]
Their seven increments are $(0,-3,4,7,0,-7,-4)$ and $(0,-3,-4,3,0,-3,4)$. Each is compared with its own reverse-and-interchange partner on component five. Independent subsets give the **same** antisymmetric polynomial in both comparisons. With $S_i=x^i-x^{-i}$ it is
\[
                  4S_3-2S_5+S_9+S_{11}+S_{17}.
\]
It is positive for every $x>1$ by comparison of the last three positive terms with $S_5$. All odd moments agree, starting at $39,6831,1634679,434461311$. Thus the adjusted ordering and the ordering after using a common denominator agree in the two experiments.

Keep the actual map $q^a(1-z^2)-zC(q)$ where $a=-\min\mathrm{supp}(T)$ and $C(x)=x^aT(x)$. The exponential of the realized length in the [pilot convention](campaign56_guardlength.md#one-oriented-integer-test) is
\[
       R=(C(q)+\sqrt{C(q)^2+4q^{2a}})/2 .
\]
Removal of the content divides $R$ by $\gcd(C(q),q^a)$. These scalar comparisons use the same maps as the LVI calculation. The group-length interpretation has the same manuscript dependency. No new manuscript assertion is needed for the polynomial comparison.

| Pair | Denominator exponents | Contents for even $q$ | Adjusted sign | Original sign | Primitive sign |
|---|---|---|---|---|---|
| $A,A^*$ | 17,17 | 1,2 | $+$ | $+$ | $+$ |
| $B,B^*$ | 11,17 | 2,1 | $+$ | $-$ | $-$ |

These signs hold at **every integer $q\ge2$**. Constant coefficients of the four cleared numerators are $1,2,2,1$. There are no linear terms, hence the even contents are as shown and all odd contents are one. On $A$ the two denominator exponents agree. On $B$ both cleared numerators have degree 28 and total coefficient sum 29. The first is monic with all remaining degrees at most 22. The second has leading coefficient two. Consequently
\[
     R_B\le q^{28}+28q^{22}+q^{11}<2q^{28}\le R_{B^*}.
\]
Content removal only strengthens the strict inequalities. Thus no increase in the number of odd moments can pay for omission of the named denominator. At the very first integer, two, this error is already present.

## What the extra mark buys

Place an observer on the actual cyclic energy lists with the same chord. The hidden choice is one of $A,B,A^*,B^*$. A forward reading sees one energy, each further reading requires one step. The observer must decide the sign of the original comparison with its partner. A signed odd trace separates the first two from the last two. The price below is the maximum number of consecutive readings including the first. With a fixed start, the mark locates site zero. A compulsory positive forward return costs a full 49 moves.

| Public record | Unknown origin | Fixed at zero | Best fixed start if freely chosen |
|---|---:|---:|---:|
| No trace | 36 | 18 | 1 at 17 |
| Trace of $A$ or $B$ | 27 | 18 | 1 at 17 |
| Opposite trace | 27 | 2 | 1 at 1 |

Without trace the complete word costs 40 readings at unknown origin. For each task sort rotations by energy, including their starting dates. The largest common prefix across different decisions occurs between two adjacent rows, since a fixed prefix occupies an interval. One further reading is necessary on that pair and suffices everywhere. The ledger retains the two starts and targets. For example $A$ at 3 and $B$ at 11 agree for 26 readings. Over the full twelve-switch population with component and signed moments public, six classes still have variable denominator or content data. Four have variable realized and primitive decisions, with a worst price of **45 readings** at unknown origin and 18 at zero. These costs belong to reading the path after disclosure. They do not include building the trace itself.
