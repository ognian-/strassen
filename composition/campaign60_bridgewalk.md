# LX · Moving the golden pentagons to a rational batch

[Predictions](sixty/bridgewalk.md) · [LIX addresses](campaign59_pentagon.md) · [Screen](sixty/bridgewalk.cpp) · [Certificates](sixty/bridgewalk.py) · [Tables](../artifacts/campaign60/bridgewalk.json) · [The extra copy and the integral order](campaign60_bridgewalkpurchase.md) · [Tests](../test_composition60_bridgewalk.py)

**On two blocks, exactly sixteen of the fifty scalar address groups must be released to recover their entire scalar demand over the rationals.** Joint weights on the old supports cannot do it. Reassigning two groups on one side of each block suffices. The obstruction even applies to specified linear readings of larger matrices. It excludes any full rational solution leaving thirty-five of those readings confined to their original addresses. The upper construction supplies the twenty-five scalar coordinates on each side. The full forty-nine on each side, with eight CZ copies and arbitrary supports, remain open.

Two features of this count matter. An individual sign cell of rank two can carry the missing field coordinate where a rank-one cell destroys it. And the obstruction is an interaction between otherwise feasible projections. In all 28 pending cases, **two** mixed readings fail together after the pure ones are taken into account. Returning the same test to long batches gives an exponential bound. The golden ratio reappears as an exact entropy constant.

## What is released

In the [four-site convention](campaign24_extraction.md) let $H(x,y)=(-1)^{x\cdot y}$ for binary words. On $4m$ copies require
\[
  \sum_{x,y} H(x,y)P_x\otimes Q_y=I_a\otimes I_b
\]
with each matrix the outer product of the two respective local site vectors. Work over $\mathbb Q$. Any common nonzero multiplier may be removed at one site.

On each of the two [pentagons](campaign59_pentagon.md#from-walsh-addresses-to-two-pentagons), order each pair as edge, diagonal. Change only the **label** of row pair $i$ to $2i+1\bmod5$. Keep the column labels. With $e=(1,-1)^\top,\ f=(1,1)^\top$, the sign cells for equal labels, neighbors and distance two on this common five-cycle are respectively
\[
 Y=ff^\top,\quad X=ee^\top,\quad
 Z=\begin{pmatrix}-1&1\\-1&-1\end{pmatrix}.
\]
Each of the $5^m$ row words and $5^m$ column words thus names a set of $2^m$ addresses on its own side.

For every word fix a linear functional taking value one on the corresponding identity, for example the specified diagonal entry. Keep a group if its reading vanishes outside its named address set. Count a release once if the reading is allowed to be nonzero elsewhere. All its old coefficients may change for free, including becoming zero. The test only uses the equations between kept groups. Within a group the entire list of coefficients may be correlated across blocks. In the actual construction each occupied address belongs to one group and its two vectors are the weighted and unweighted coordinate vectors. Thus even the upper bound uses four separate maps.

## A sharper one-block obstruction

For a row pair let $D,S$ be difference and sum of its weights. Write $E,T$ on the column side. The three types give
\[
 ST=1\ (Y),\qquad DE=1\ (X),\qquad DT-ST-DE-SE=2\ (Z).
\]
In a connected component of the $X$ graph all row differences agree and all column differences are their reciprocals. If a $Z$ cell has $DE=1$ then it demands
\[
 \frac E T=G\left(\frac S D\right),\qquad G(z)=\frac{1-z}{3+z}
\]
in projective coordinates. A return by $G^2$ would give $z^2+4z-1=0$ and has no rational point, including infinity.

**Even after deleting one row and one column at different labels the table is impossible.** By simultaneous rotations and reflection only two cases need checking.

* Delete row 0 and column 1. Rows 2 and 4 and columns 2 and 4 are in one $X$ component, by column 3, row 3 and the path from row 4 through column 0 and row 1 to column 2. The two diagonal cells identify $S/D$ with $E/T$ at each label. The off-diagonal cells demand the two-step return.
* Delete row 0 and column 2. Rows $1,2,4$ have common difference $A$ and columns $0,1,3$ have difference $1/A$. Row 3 and column 4 have differences $B,1/B$. Set $d=A/B$ and $(x,y,z)=(S_1,S_4,S_3)/A$, all nonzero by the diagonal equations. Cells $(1,3),(4,1)$ give $z=G(x)$ and $x=G(y)$. Cells $(1,4),(3,1)$ require
  \[
    (1-x)/y=2+d(1+x),\qquad (1/d-z)/x=2+1/d+z .
  \]
  Using $y=(1-3x)/(1+x)$, forced finite by $x=G(y)$, gives
  \[
  d(1+x)(1-3x)=-1+6x-x^2,\qquad
  d(1+6x+x^2)=(1-x)(3+x).
  \]
  Cross multiplication yields $x^4+2x^3-10x^2-2x+1=0$. Neither possible rational root $1,-1$ works.

Deleting the **same** label at both ends can succeed. Delete 0, use $D_i=(-1)^{i+1}, E_i=-D_i$ and set $S_i=T_i$ to $-1,-1,1,1$ on $1,2,3,4$. This uses the freedom to vanish inside a group.

Consequently any two release sets $U,V$ on one block must satisfy the following test $L(U,V)$. Their sizes sum to at least two, and when they are both singletons they must agree. In particular with one side intact, at most three groups on the other can be kept.

## Two blocks

Let $R_i,C_i$ be five-bit masks of released second labels on row and column groups whose first label is $i$. For a fixed first cell of type $X$ or $Y$, project each side through the corresponding $e$ or $f$ in the first factor. The remaining block is an ordinary one-block header. This argument would fail for a cell of rank two.

There is more information when an observer is reused. Facing column $i$, either row $i-1$ or row $i+1$ uses the **same** $e$ on the column side. For each second label one may therefore choose whichever of those rows keeps it. The necessary tests are
\[
 L(R_i,C_i),\quad L(R_{i-1}\cap R_{i+1},C_i),\quad
 L(R_i,C_{i-1}\cap C_{i+1}),
\]
and the same three on transposed masks. A union of two sets of available readings becomes an intersection of their release masks. This is the point at which the information retained between requests changes the bound.

Suppose fifteen releases suffice. Fewer can be extended to fifteen freely. Interchange the sides to make $k=\sum_i |C_i|\le7$. The swap is legal because reversing both slots of each pair conjugates $Z^\top$ to $Z$ while fixing $X,Y$. Simultaneous dihedral relabelings in each factor and exchange of factors preserve the test. The [screen](sixty/bridgewalk.cpp) takes the lexicographically least $C$ in that orbit. Its first mask is 0 or 1 since some fiber has size at most one. For each candidate discard it when the sum of
\[
 \max(0,2-\min(|C_i|,|C_{i-1}\cap C_{i+1}|))
\]
over $i$ exceeds $15-k$, in either orientation. Then enumerate **all** $R$ at the remaining cost, in step-two order to check each intersection on formation. Check the closing edge and transpose too.

| $k$ | Representatives after the cost cut | Row masks passing the first orientation | Passing both |
|---:|---:|---:|---:|
| 0 | 1 | 132280 | 10 |
| 1 | 1 | 53358 | 2 |
| 2 | 5 | 104545 | 2 |
| 3 | 19 | 101218 | 1 |
| 4 | 88 | 105579 | 2 |
| 5 | 309 | 52327 | 1 |
| 6 | 306 | 10669 | 2 |
| 7 | 149 | 4526 | 8 |

### The two conflicting readings

Take a graph with one vertex per kept group and choice of sum or difference in each factor. A cell of type $X$ or $Y$ in both factors connects the corresponding row and column vertices. It asserts that the product of those two measured values is one. On every component containing an edge write the common row value as $a$ and the common column value as $1/a$.

Now use a cell with one $Z$ and one rank-one factor. Fix the channel of the latter. In the $Z$ factor, if the two difference vertices are in a common component $a$, and the sum vertices belong to components $b,c$ on row and column respectively, its equation is
\[
                         c/a=G(b/a).
\]
A second cell interchanging $b,c$ with the same $a$ is enough. All three components must have edges since each appears at both ends. This test tracks the **same joint coefficient** through two different contractions.

Every remaining mask has such a pair. For example $R=(11,22,13,26,21)$ and $C=(0,0,0,0,0)$ fail at row $(0,2)$ against column $(4,4)$ together with row $(0,4)$ against column $(1,2)$. The [receipts](../artifacts/campaign60/bridgewalk.json) give the two cells for each mask, in first-to-last order of the fibers and with bit 0 the second label 0. The independent test reconstructs each component from the actual address signs.

### Attaining sixteen

Here are integer maps for a single $5$ by $5$ header. A parenthesis lists an address and its weight.

| Label | Row addresses | Column addresses |
|---:|---|---|
| 0 | $(10,-10),(3,-40)$ | $(15,-32),(11,-4)$ |
| 1 | $(1,120),(5,135),(6,-45)$ | $(14,-120),(12,-180)$ |
| 2 | $(7,45),(2,15)$ | $(13,45),(5,-15)$ |
| 3 | $(14,45),(8,15)$ | $(6,45),(1,-15)$ |
| 4 | $(0,-182),(4,-198),(9,-176),(13,-198)$ | $(10,-120),(3,-180)$ |

To obtain them, take unit row differences on $0,2,3$ and sums $-5/3,2,2$ there. Solve the opposite equations for the five pairs. Find two further solutions supported on disjoint subsets of the ten remaining addresses. The displayed scales are 30 and 60. All 25 entries give 1800. Squaring the layout gives $1800^2$ at all 625 requested coordinates, with zero elsewhere by disjointness. Exactly $25-3^2=16$ row groups change and all column groups stay.

**Rank-two control.** Freeze just one second cell of type $Z$, for example row 0 against column 2. All five first labels on each side now work on their old two-block supports. Take the two coefficients of each LIX golden scalar weight in the basis $1,\varphi$. Use them directly on the two row slots of the frozen cell and apply $2Z^{-1}$ to the two coefficients on the column side. Their contraction gives twice the constant coefficient of the field product, since $\varphi^2=1+\varphi$. The replay gives ten throughout. This experiment supplies one context to the whole first header. It cannot serve the other second labels at the same time.

## Long batches and the return to angular measurements

Let $\mathcal A,\mathcal B\subseteq\{0,\ldots,4\}^m$ be the kept groups, with sizes $a,b$. The two-block result gives $a+b\le34\cdot 5^{m-2}$ for $m\ge2$ by fixing equal labels on every other coordinate. A different argument gets stronger with length.

**Two-sided bound.** Put $\rho=\cos(\pi/8)$. Then
\[
             a+b-5^m\ \le\ \rho^m\sqrt{ab}.
\]
In particular $a+b\le 5^m/(1-\rho^m/2)$. The proportion of all groups that must be released tends to at least one half. Repeating the construction above keeps $5^m+3^m$, so the limiting proportion is exactly one half for the scalar task.

Let $M$ be the five-cycle adjacency matrix. Count the pairs in $\mathcal A\times\mathcal B$ adjacent in every coordinate. The ambient graph is $2^m$-regular on either side, so there are at least $2^m(a+b-5^m)$ such pairs. For the upper bound apply $M$ one coordinate at a time to the indicator of $\mathcal A$, ending with the inner product against the indicator of $\mathcal B$. At each intermediate state the past column labels and future row labels are fixed. Delete states from which no word of $\mathcal B$ remains possible. Every counted pair still has its unique path.

On a single step with this past and future, the possible row and column labels satisfy the one-block test. Indeed on all past coordinates the column is fixed while the row may be either neighbor. On future coordinates the reverse holds. All possible pairings there have the **same** rank-one table $X$. Choose one compatible history on each side per label and project every other coordinate. This proves the test even if different histories were chosen for every label.

The local transfer is therefore a submatrix of $M$ whose bipartite graph is an induced subgraph of a ten-cycle. At most eight vertices survive. For four on each side the deleted labels coincide, cutting the cycle into two four-vertex paths. With five against three, removal of two same-side vertices leaves no path longer than seven vertices. Every smaller case has at most seven. Thus the local norm is at most $2\cos(\pi/8)$ by the sine eigenvectors of a path. Each full step is a direct sum of these submatrices followed by a reindexing. The product and the two indicator norms give the claimed bound.

### All columns kept

Here one can improve the estimate to
\[
            3^m\le\max a\le(5\varphi/2)^m,\qquad
            \varphi=(1+\sqrt5)/2.
\]
Let $U$ be uniform on the kept rows and let $V$ be a uniformly selected adjacent word, independently choosing a neighbor in each coordinate. Use natural logarithms. Condition at step $j$ on $(V_{<j},U_{>j})$. The possible $U_j$ occupy at most three labels by the preceding argument, since all five column labels are available. Conditional on $U_j$ the new neighbor is still a fair choice.

Here is the sharp one-step entropy calculation. Two input labels share an output when they have distance two. On at most three labels this overlap graph is a subgraph of a three-vertex path. If it is the full path, assign weights $1,\varphi,1$ to the possible inputs in order. Given the output, normalize the weights on its possible predecessors. For each input the product of its two assigned posterior probabilities equals $\varphi^{-2}$. An endpoint has one private output. The middle input has probability $1/\varphi$ at both. With only one edge or none, uniform weights give products at least $1/2$. Thus the conditional entropy of the input given the output is at most $\log\varphi$ by the cross-entropy bound. The limit is attained on a full path by input probabilities proportional to those three weights. This optimality is local.

Expanding $H(U\mid V)$ in reverse order and dropping $V_{>j}$ bounds it by $m\log\varphi$. Now
\[
 \log a+m\log2=H(U,V)\le m\log5+m\log\varphi .
\]
This derivation finds the same golden constant from overlap probabilities that the arithmetic calculation found from a forced ratio. It makes no identification of the two optimization problems. To test the connection further, ask whether the two sharp local posterior distributions of adjacent steps can coexist with the mixed $Z$ equations. In reverse, require the recovered angular observer to preserve the **joint** sum and difference channels on the two recorded bad cells. Keeping only the separate cycle spectra loses the calibration used by that test.

## Scope and replay

See [the purchase comparison](campaign60_bridgewalkpurchase.md) for what changing a factorization costs when it cannot be replaced after disclosure. Use `python -B -m composition.sixty.bridgewalk --out /tmp/bridgewalk.json` with a C++17 compiler and `python -B -m unittest -v test_composition60_bridgewalk`. Both panels have independently matched replays. The screen does not assume minimal spans, the existence of an isolated pair in a nonscalar component, or an integral lift. Conversely it gives no classification of solutions in which the named functionals have already spread. At eight CZ copies it leaves the rational $49$ by $49$ target open. At **nine** copies the unrestricted target follows immediately by projecting the [three-copy $4$ by $4$ construction](campaign24_extraction.md) cubed, which gives $64$ by $64$. The two-copy auxiliary lower bound concerns a different operation.
