# A sharp threefold improvement in both ring metrics

[Prediction](fiftyseven/extremes.md) · [Clock counts](fiftyseven/reflection.py) and [checks](../artifacts/campaign57/reflection.json) · [Direct growth](fiftyseven/armlimits.py) and [ratios](../artifacts/campaign57/armlimits.json) · [Compass controls](campaign57_ringcompass.md) · [Tests](../test_composition57_armlimits.py)

Keep the [LV dimension problem](campaign55_matched.md) with equal cyclic powers and equal counts through $w$ rings. Its normalized supremum is $N(w)=w\alpha^w\Delta(w)$. The [LVI witness](campaign56_twolimits.md) extends to infinitely many distinct witness limits **in each parity**. Its best possible improvement within the two-width construction below is a factor of three. Moreover the improved lower bound on $N$ holds along *all* large windows of either parity.

| Metric | Lower bound on odd liminf | Lower bound on even liminf |
|---|---:|---:|
| Plane | 0.03675422 | 0.08873253 |
| Binary address | 0.00634126 | 0.01541822 |

Entries are rounded. The exact bounds are $L_*/\alpha,L_*$ below. These are sharp suprema of limits for fixed carrier pairs in the indicated construction. They need not be upper bounds for the unrestricted problem. The [LVI parity argument](campaign56_twolimits.md) for the actual supremum continues to hold.

## The local extremum

Take two cyclic sign lists $x,y$ of the same even length $L$ with matching powers. Let $I_i$ record a change of sign from date $i-1$ to $i$. Use $s$ for their number, $p=s/L$, $n_{ij}$ for adjacent counts in $I$, $A$ for the count of `111` and $B$ for that of `101`. The first two lags of the powers determine $s,n_{ij}$. Indeed $n_{01}=n_{10}$ and $2n_{10}$ counts unequal signs two apart. At lag three the sum of
\[
           (1-2I_i)(1-2I_{i+1})(1-2I_{i+2})
\]
agrees. Its only remaining terms are $4(A+B)-8A$. Thus $\Delta B=\Delta A$.

Put $q=|\Delta A|/L$. The two incident pair counts give
\[
             Lq\le\min(n_{11},n_{10},n_{00}),\qquad
             q\le\tfrac12\min(p,1-p).
\]
In fact if the difference is positive the first bound improves by one. In a cyclic record, $n_{11}-A$ counts runs of ones of length at least two. This number lies between one and $\min(n_{11},n_{10})$ if $n_{11},n_{10}>0$. Likewise $n_{10}-B$ counts runs of zeros of length at least two. This proves both bounds with the integer saving.

For $4\mid L$ the saving from $L/4$ is at least **two** when the difference is positive. Equality at $L/4-1$ would force all four pair counts to equal $L/4$. The smaller $A,B$ would have to vanish. Every run would then have exactly two letters, so the corresponding $x$ or $y$ has period four. Autocorrelation at four forces the other to have the same period. Their change counts then preclude a difference. At length twelve the earlier pair, with the alternating sign removed, attains $3-2=1$.

## Sharpness by an orthogonal reflection

Put $h=4b+t$, $t\in\{2,0\}$, $b\ge2$ even, $L=4h$. Take four consecutive arms indexed by $r=0,1,2,3$ with dates $j=0,\ldots,h-1$ in each. Let $H_{rc}$ be $(-1)$ raised to the binary dot product of $r,c$. Set
\[
 x_{rh+j}=\epsilon_j H_{r,(j+2)\bmod4},
 \qquad \epsilon_j=\begin{cases}+1&j<h/2,\\-1&j\ge h/2.\end{cases}
\]
Obtain $y$ by flipping just column type zero. This applies $I-2P$ for the average $P$ of the four shifts by whole arms. It is an orthogonal transformation commuting with the one-date shift. Thus every autocorrelation agrees, even if the same column is first repeated equally in the four arms. There are equally many positive and negative unanimous columns.

Stretch each date in the raw signs, then multiply the *entire* stretched list by $(-1)^j$ at absolute position $j$, using zero as the origin. Use widths $m$ on even dates and $m+d$ on odd dates. Take $d=0$ on either design and additionally $d=1$ for $t=0$. Each arm has even stretched length. Hence both the mean zero and power equality persist after modulation, replacing signs by $3+\sigma$ and interleaving the compulsory 3.

Put $e=2m+d$. Any $e+1$ consecutive outer letters meet at most three raw dates. Here is why the counts agree even with the phase sensitivity of the widths. At an aligned start, across the four arms every affected product of signs on these dates has zero sum unless only the unanimous column occurs to odd order. Indeed each neighboring column is nonconstant and the two other columns are orthogonal. For $t=2$ no affected triple crosses the seam. For $t=0$ the last unanimous column has only type 1 to its right on that arm, and the next neighbor is $H_{r+1,2}=H_{r,3}$, still orthogonal to type 1. In the exceptional single-column term sum over the unanimous columns. They all occur at the same width phase and modulation phase since four dates advance $2e$ sites. Their signs balance. Expanding indicators of specified sign tuples proves equality of counts, with every starting offset included.

Conversely, an outer window of $e+2$ letters can ask for repetitions on its first and last edges and a repetition at either of the two possible intermediate boundaries (just one when $d=0$). Repetitions occur precisely at a boundary with $I_i=1$. The endpoints must be two raw steps apart for $m\ge2$, and the same holds for $m=1$ since one step is shorter than $e$ and three are longer. This reads $A$. So the last matched ring window is exactly $2e+2$.

| Tail $t$ | $s$ | $n_{11},n_{10},n_{00}$ | $A(x),A(y)$ | $B(x),B(y)$ |
|---:|---:|---|---|---|
| 2 | $8b+6$ | $4b+4,4b+2,4b$ | $4b-1,4$ | $4b-1,4$ |
| 0 | $8b$ | $4b,4b,4b$ | $4b-3,4$ | $4b-4,3$ |

The table can be checked at $b=2$ and extended by adding one full period of four in each half arm as $b$ increases by two. All length-four sign neighborhoods across each half seam are unchanged. Internally the four original rows give constant, alternating and two half-period sign patterns. Their change rows are constant zero, constant one and two alternating records. After flipping, each row has an odd minority of one in four, giving change runs 0011 up to rotation. Thus each insertion across four arms contributes $8$ to $s$, four to each pair count and four to each of $A(x),B(x)$, zero to $A(y),B(y)$. In both designs $p\to1/2$ and $q\to1/4$.

## Trace calculation for every fixed carrier

More generally use any fixed equal-power pair above which preserves the powers and supplies the matched counts through $e+1$ outer letters after modulation. In the unequal width case require common counts of the **unit** change gaps of each width. This follows for both designs from the three-date argument by conditioning also on starting parity. The same calculation includes the old pair for odd $m$. Let
\[
 c=z+z^{-1},\quad \alpha+\alpha^{-1}=\sqrt{c^2+c+2},\quad
 K=\frac{1+c}{\alpha+\alpha^{-1}},\quad
 \delta=1-K^{-2},\quad \theta=-\alpha^{-2},\quad M=Le/2 .
\]
In the [LV symmetric coordinates](campaign55_matched.md#A-simultaneous-change-of-coordinates) let $J$ swap axes and let $H=AJ$ for the matrix $A$ of the first letter. The second matrix is $JAJ$. Multiplying along the outer record of length $M$ leaves a $J$ exactly at a repetition, so the trace is that of $\prod_i H^{g_i} J$ where $g_i$ are the stretched gaps between successive changes in $x$. Interchanging the names of the initial letters conjugates the product. If $s=0$ the difference is zero.

In the eigenbasis of $H$, its eigenvalues are $\alpha,-1/\alpha$. The diagonal entries of $J$ are $K,-K$ by $\operatorname{tr}(HJ)=1+c$. Its off-diagonal entries multiply to $1-K^2$. Normalize the product trace by $\alpha^M K^s$ and expand over the set $U$ of gaps taking the second eigenvalue. The weight is
\[
        (-1)^{|U|}\delta^{r(U)}\theta^{\sum_{i\in U}g_i}.
\]
Here $r$ counts cyclic runs in a proper nonempty subset and is zero for the empty and full sets. Each entry into and exit from a run contributes one off-diagonal pair. The sign counts the remaining negative diagonals as well.

Suppose $q>0$. Then $s\ge4$ since $n_{11},n_{10}$ are both at least two. To order $|\theta|^e$ the only potentially unequal terms are the following.

* A single gap spanning two raw steps, counted by $B$. Its weight is $-\delta\theta^e$.
* Two neighboring unit gaps, counted by $A$, of combined width $e$. Their weight is $\delta\theta^e$. All unordered pairs of unit gaps, initially priced as disjoint at $\delta^2$ times the corresponding monomial, are already common by their width counts. Thus the remaining coefficient is $\delta-\delta^2$.

Three raw steps already cost at least $3m$. The coefficient difference is
$-\delta\Delta B+(\delta-\delta^2)\Delta A=-\delta^2\Delta A$.
For a fixed carrier the normalized trace starts with $1+O(|\theta|^m)$. Taking the logarithm and then passing from trace to top eigenvalue preserves this first unequal term, since the determinant is one and $M>e$. For $q=0$ the same conclusion about the vanishing leading coefficient follows directly for $s\ge4$. For $s=2$ the two changes determine a single interval up to inversion of signs and rotation. The mean-square term of the power fixes its shorter raw length, and if the stretched lengths can differ their common stretched mean-square fixes it again.

## Two metrics and both parities

In the plane use $z=1$. At the even window $w=2e+2$ divide the absolute log gap by $2M\log(3/2)$ and multiply by $w\alpha^w$. For addresses evaluate at the zero $z_a^7\alpha(z_a)=1$ and put $\beta=d\log\alpha/d\log z$, $D=7+\beta$ there. Each finite zero satisfies
\[
 \log z_m=\log z_a-\frac{2p\log K}{eD}+O(e^{-2}).
\]
Indeed the extra pressure per outer step is $(s/M)\log K+O(|\theta|^m/M)$. The trace expansion is locally uniform with derivative losing only a linear factor in $m$ for fixed carriers. The mean value theorem applied at one zero now gives the address difference. Evaluating $\alpha^{-2e}$ at this shifted zero contributes $K^{4p\beta/D}$. Thus the even limits are
\[
 L(p,q)=
 \begin{cases}
 4\alpha^2\delta^2 q/(2\log(3/2)) & \text{plane},\\[2pt]
 4\alpha^2\delta^2 q K^{4p\beta/D}/(D\log2) &\text{address}.
 \end{cases}
\]
The odd limits are smaller by $\alpha$. The signed order of the pair reverses when the sum of widths changes parity, as checked against direct matrix products.

The maximum over the local bounds on $q$ is $L_*=L(1/2,1/4)$. In the address case $0\le-4\beta\log K/D<2$ since $-1\le\beta\le0$, $D\ge6$ and $1<K<2$. Thus the bound proportional to $pK^{4p\beta/D}$ increases up to $1/2$ and the one with $1-p$ decreases thereafter. No finite carrier reaches this price. The $t=0$ construction realizes $L(1/2,1/4-7/(16b))$ for every even $b\ge2$ and for **both** width choices. The original LVI pair has $p=1/2,q=1/12$. For each fixed $b$, taking $m\to\infty$ with the two width choices covers every sufficiently large even window and its odd predecessor. Then let $b$ grow. This proves the claimed liminf bounds without assuming uniform trace errors in $b$ or interchanging a supremum and a limit.

All these dimensions belong to the closed sets of possible histories. A single orbit from a repeated finite choice and the countable collection of such periodic histories each have Hausdorff dimension zero.
