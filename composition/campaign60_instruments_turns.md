# LX · The entire turn law and the mark lost at a branch

[Prediction](sixty/instruments.md) · [Planar walks](sixty/instruments_turn.py) · [Exact counts and ordered traces](../artifacts/campaign60/instruments_turn.json) · [Original triangle](campaign58_preview.md#7-a-planar-turn-example-from-a-triangle-to-a-nonvanishing-limit)

Pairwise independence can persist under the single-tour requirement at every multiplicity. On these actual planar families all the missing information has a simple form. The joint probability is the independent product minus **one product of signed functions**. The first interaction can require arbitrarily many physical corners.

## A physical family

Take $q\ge1$ odd. Trace the triangle $E^{4q}N^{4q}D^{4q}$ with $E=(1,0),N=(0,1),D=(-1,-1)$. Split only the first side into $q$ length-four segments. There are $r=q+2$ segments. Keep the direct route along every segment. In cyclic direction order let $U$ be the direction of a segment of length $b$, and $U_-,U_+$ the preceding and following directions. Add a second lane
\[
                        U_-\,U^{b+1} U_+ .
\]
On every second E segment interchange $U_-$ and $U_+$. These paths have the prescribed endpoints. Along the first side, the parallel runs alternate between heights $-1,+1$. At height $-1$ each extends one step before its start, at $+1$ one past its end. Runs at a common height are separated. The other two parallel runs are on $x=4q+1$ and $y=x+1$, starting or ending one step outside the neighbouring straight sides. They meet no interior vertex of the E lanes or each other. In particular the first and final E detours are exterior. This supplies every odd $r\ge3$. The algebra below also applies to the earlier length-one triangle.

Give every edge multiplicity $m$ and start at the origin. Internal vertices have a forced continuation. A based walk is exactly a choice of $m$ direct rounds among $N=2m$ for each of the $r$ segments, independently. There are $\binom{N}{m}^r$ based words. Let $X_i$ count direct arrivals on segment $i$ continued by a detour on the next one. This is measured on the consecutive physical edges, including the final crossing of the root. The last comparison changes the round by one. The independent random variables are the round subsets, while the observations $X_i$ use **overlapping** pairs of them.

## The full signed correction

For $0\le x\le m$ put
\[
 p(x)=\frac{\binom m x^2}{\binom{2m}m},\qquad \lambda(x)=1-\frac{2x}{m}.
\]
For a uniform complete based walk,
\[
 \Pr(X_i=x_i,\ 1\le i\le r)=
 \prod_i p(x_i)\left(1-\prod_i\lambda(x_i)\right).
\]
In particular every proper sublist is independent. For arbitrary functions $f_i$ of a single count the deviation of the joint expectation from the product is $-\prod_i\mathbb E_p[f_i\lambda]$. These deviations are also the spanning cumulants. Thus observing only functions perpendicular to the signed slope at even **one** corner completely loses the joint term. Since $\operatorname{Var}_p X=m^2/(4(2m-1))$ by sampling without replacement,
\[
 \operatorname{cum}(X_1,\dots,X_r)
 =(-1)^{r+1}\left(\frac{m}{2(2m-1)}\right)^r .
\]
The triangle gives the old third cumulant. At fixed odd $r$ the limit is $4^{-r}$. Conditioning on the first lane leaves all the counts jointly unchanged in distribution by simultaneous complementation of all the columns. Fixing both outside round subsets instead gives a different law. On two adjacent comparisons with the middle column still free, the covariance is $N a^\top c/(16(N-1))$ for the outside balanced sign vectors $a,c$ in aligned round order, by their common middle column's covariance. Independent local pairing gives the product of the $p$ laws.

### Why there is only one correction

On functions of the $m$-subsets let $K_x$ average over neighbours at exchange distance $x$. Conditioning successively and imposing the final round permutation $P$ gives the normalized probability ratio
\[
                         \operatorname{tr}(K_{x_1}\cdots K_{x_r}P).
\]
Each directed step at that distance has probability $1/\binom m x^2$ under its kernel. The independent denominator accounts for all $r$ initial choices, so the trace carries no additional volume factor.

Write $V_j$ for the span of indicators $[J\subseteq S]$ for $|J|=j$. These spaces are nested by summing over one-site extensions. The $j$-site indicators are independent for $j\le m$. Indeed the one-level inclusion map $U_a$ from functions on $a$-subsets to functions on $(a+1)$-subsets satisfies
\[
 U_a^\top U_a=U_{a-1}U_{a-1}^\top+(N-2a)I
\]
by counting equal and one-swap pairs, with the absent term zero at $a=0$. Hence each map up to level $m$ is injective. The composite gives the required indicators up to a common factorial.

The image under $K_x$ of a $j$-site indicator depends only on $|J\cap S|$. Expand in $\binom{|J\cap S|}{i}$, sums of $i$-site indicators. The coefficient at $i=j$ depends only on $j,x$, so $K_x$ acts by a scalar on $V_j/V_{j-1}$. On constants it is one, and on the first quotient it is the difference of retention and entry probabilities $1-x/m-x/m=\lambda(x)$. The trace of $P$ on each quotient is the difference between the counts of fixed subsets at levels $j,j-1$, by the inclusion basis. For a single $N$-cycle this gives $1,-1,0,\ldots,0$. Taking the trace down the filtration proves the formula.

### A seam with one fixed round

For an assigned permutation with cycle sizes $d_i$, the fixed-subset polynomial is $\prod_i(1+z^{d_i})$. At $m=2$, with one fixed round and a three-cycle, the three quotient traces are $1,0,-1$. The last eigenvalues at distances $0,1,2$ are $1,-1/2,1$. Indeed the distance-zero operator is the identity, distance two is complementation acting by $+1$ on degree two, and the weighted sum of the three kernels is uniform averaging. On three comparisons the ordinary mixed centred product vanishes, but using $(X_i-1)^2-1/3$ at every position gives **$-1/27$**. All 216 round assignments are counted individually. This seam produces two labelled circuits. Replacing it by a single unmarked tour would change the experiment. The comparison separates the **arity** of a necessary measurement from its **degree**, as in the [frequency jets](campaign60_instruments_frequency.md).

## One light attachment

Attach $g\ge1$ copies of the loop $DEN$ to $(1,-1)$ on the first detour. Its two new vertices are below the first horizontal lane. A disconnected copy has no complete tour on the combined support. At the single attachment every detour visit may take a run of the new loop before continuing. There are $\binom{m+g-1}{g}$ choices for distributing the excursions over the $m$ visits. The old trace obtained by deleting these words is still uniform. The corresponding internal multinomial multiplier is $\binom{m+g}{g}$. The last-exit multiplier, normalized by the product of degrees off the root, is **$m/(m+g)$**. Without this attachment every last-exit selection off the root reaches it. At the new gate it must choose one of the $m$ onward exits. This directly compares the tree and local factors used in the [ellipse work](campaign57_profilegain.md#first-test-the-boundary-by-itself).

Now keep the actual ordered trace and count the direct-to-first-detour turns **only if they continue through the gate without an excursion**. Write $Y$ for this surviving mark. Conditional on $X_r=x$, the conditional law depends only on $x$, since the weak composition of $g$ is independent and exchangeable. With falling factorials,
\[
 \mathbb E[(Y)_j\mid X_r=x]=(x)_j
       \frac{\binom{m-j+g-1}{g}}{\binom{m+g-1}{g}},
 \qquad 0\le j\le m.
\]
At $j=m$ the numerator is zero. In particular the mixed cumulant on the released readings is multiplied by **$(m-1)/(m+g-1)$**. One visit destroys the mark completely while the tree factor remains positive. The earlier unconditioned edge counts alone do not report this change.

| Segments | Multiplicity | Added loops | Actual walks | Original cumulant | Uninterrupted |
|---:|---:|---:|---:|---:|---:|
|3|1|1|8|1/8|0|
|5|1|0|32|1/32|1/32|
|7|1|0|128|1/128|1/128|
|3|2|2|648|1/27|1/81|
|5|2|0|7,776|1/243|1/243|

The check spells out every directed walk in these rows, tests the entire spatial count table and compares actual ordered visits to their round labels. The attachment is a thin-support control. It does not improve the dense ellipse's asymptotic remainder. Next place two genuine contacts on one lane and measure whether the interruption probability still factors after the gate labels are lost.
