# Campaign LIV · An infinite integral family with fourteen different labels

[LIV scope](campaign54_plan.md) · [Inverse construction](campaign54_veronese.md) · [Four-point theorem](campaign54_involutions.md) · [Checker](fiftyfour/latticefour.py) · [Integers and products](../artifacts/campaign54/latticefour.json)

For every $n\ge3$ with
$$
                          n\equiv 2,10\pmod{12}
$$
there is an integer fourteen-product scheme for $2\times2$ by $2\times4$ multiplication that stays coupled over the rationals even after grouping short labels. The schemes at different $n$ are inequivalent under independent rational changes of the two short spaces and of the block space, permutations and scalar transfers. In this fixed four-point chart **the two residue classes are necessary**, even when the remaining slopes are free.

## A translation with consecutive points

Take $R_1=I$ and $R_2=\left(\begin{smallmatrix}1&0\\-2n&1\end{smallmatrix}\right)$. In the [four-point coordinates](campaign54_involutions.md#four-nonzero-entries-force-an-involution) the relative map is $x\mapsto x+2n$. Both full points are at infinity. Take the four points $x_i=i$ for $0\le i<4$ and their partners $y_i=n+3-i$. The involution condition holds since twice the intercept equals $2n+\sum_i i$. For $n\ge3$ the off-diagonal exclusions hold.

Use the four polynomials
$$
 T=((n+1)(n+2),\ (n-1)(n+2),\ (n+1)(n-2),\ (n-1)(n-2)).
$$
The mixed lines are proportional to $(12,T_i)$ and $(T_{3-i},12)$ respectively. In (1) of the [inverse construction](campaign54_veronese.md#the-parameters), the directions themselves are $(i,1)$ and $(-1,n+3-i)$. At infinity use $(1,0)$ and $(0,1)$ with the full planes. The key identity is
$$
 (n+3-i-j)T_{3-j}+(3-n-i-j)T_i=[i=j]K_i,\qquad K=(12,-4,4,-12).
$$
It follows by expansion. Hence the mixed matrix for these representatives is diagonal with entries $12K_i$. It is invertible, so the four-point matrices $U,V$ and both quadratic frames are invertible. Every rank-one block corresponds to a different short label. Four come from the diagonal and eight from pairing a full point with a finite point. Together with the two full terms they give fourteen. The mixed lines force coupling by the [projection test](campaign54_involutions.md#the-split-cases).

## When is the return integral?

Normalize both sets of lines to primitive integer columns. Allow any choice of rational slopes meeting the mixed zero equations. They are unique up to common reciprocal scaling, so the mixed entries in slope coordinates with second coordinates one are still $K_i/T_i$. If the primitive second coordinates are $b_i,d_i$ in absolute value, the mixed entries have magnitude
$$
                             |K_i| b_i d_i/T_i.                          \tag{1}
$$
Unimodularity of $\Lambda$ requires these integers to be units. Indeed each nonzero block has rank one and there are exactly twelve. Factor each over the integers and take the determinant of the resulting square bases. An integer divisor of all entries of any one block divides the determinant. Thus $|K_i|$ must divide $T_i$ for each $i$. The factors of four require $n=2\bmod 4$, and the two factors of three require $3\nmid n$.

Conversely, in the two allowed classes normalize the displayed representatives by $g_i=\gcd(12,T_i)$ and $g_{3-i}$ respectively. Then $g_0=g_3=12$ and $\{g_1,g_2\}=\{4,12\}$. Every diagonal entry $12K_i/(g_i g_{3-i})$ is a unit. The mixed diagonal matrix factors through the two four-by-four matrices $U,V$ in the involution proof, with middle matrix of determinant one. Both matrices are thus unimodular. On each side the full point supplies two unit pivots in the quadratic frame. The remaining matrix is exactly $U$ or $V$ up to signed orders. Consequently both quadratic frames are unimodular. The middle inverse (4) in the [construction](campaign54_veronese.md#the-residual-tensor-has-an-explicit-inverse) is also unimodular on the integral traceless spaces and their duals, as its inverse (3) is integral. Thus $\Lambda$ is unimodular. This proves sufficiency without bounding the products by sampling.

These are different rational schemes. In the first projective line only the full point is incident to four occupied rank-one labels. All four finite points are incident to two. Their set $\{0,1,2,3\}$ and the full point must therefore be preserved between two members of the family. The only possible maps are the affine identity and reversal. They can change the increment $2n$ to its negative only, as can exchanging the two invertible terms. Distinct positive $n$ cannot be identified. The argument keeps the two short axes ordered.

## Checks and boundaries

The [checker](fiftyfour/latticefour.py) verifies the polynomial identity, both frame determinants and the full inverse determinant through $n=26$. It checks the integer divisibility and normalized index through $n=10002$. The first eight successes have the following heights in the indicated bases, with integral column lattice factorizations.

| $n$ | 10 | 14 | 22 | 26 | 34 | 38 | 46 | 50 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Maximum magnitude | 484 | 1,560 | 5,290 | 9,450 | 19,600 | 28,860 | 48,598 | 64,974 |

All 256 original coefficients were checked by unbounded integer arithmetic in each example. For each of these eight, grouping gives fourteen labels and a one-dimensional commutant over the rationals, seven labels and a four-dimensional commutant after reduction modulo two. The [archive](../artifacts/campaign54/latticefour.json) includes the factors for 10 and 14. These heights are construction costs. Their minima under joint basis changes remain open. The [height-one example](campaign54_veronese.md#a-four-block-example-with-fourteen-different-short-labels) uses a different pattern.
