# Campaign LIV · When a new block may jump backwards

[Protocol](fiftyfour/compression_plan.md#positive-rates-when-a-new-word-can-jump-backwards) · [Finite ordered words](campaign54_pathfront.md) · [Calculation](fiftyfour/radiusrate.py) · [Exact inequalities](fiftyfour/_radiusproof.py) · [Results and algebraic numbers](../artifacts/campaign54/radiusrate.json)

**The most ambiguous radius transcript can require switching between two different blocks.** On the square starting at integer 2 with the 32 public marks, the best repeated triple is $(4,3,7)$. Alternating $(5,2,4)$ with $(4,4,7)$ grows the list about 15% faster per block. The alternating transcript attains the best exponential rate over **all** choices, including arbitrary nonperiodic choices. Repeating the best fixed triple would understate the worst missing information by 0.20175 bits per block.

For a path on the [32 labelled sites](fiftyfour/_compass.py) announce the initial site, the block length $b$ and every successive distance. At the first step of each block any destination is legal. The remaining $b-1$ moves must be nondecreasing in label order. Zero means repeat. Write $L_m$ for the largest number of lifts of any one such transcript of $m$ blocks. The required supplement in the worst case is $\lceil\log_2 L_m\rceil$ bits by indexing the list. This conditions on the entire transcript. It leaves out its transmission, the cost of computing the index and the effects of requiring an earlier decision.

## Exact rates

The entries give $\lim L_m^{1/m}$ per block rounded to six places and one attaining period. The [archive](../artifacts/campaign54/radiusrate.json) specifies each exact value by a polynomial for the product over the period and an isolating interval, with the per-block value enclosed to $10^{-16}$. The bar separates two successive blocks. Integer offsets 1 and 2 mean placing mark $p_j$ at spiral address $p_j$ and $p_j-1$ respectively, with address 1 at the origin. No numerical constraint on paths is used.

| Board | One step | Two steps | Three steps |
| --- | --- | --- | --- |
| Square | 9.152336 · 2 | 49.567260 · 22 | 172.622001 · 324 |
| Reverse square | 9.152336 · 2 | 49.567260 · 22 | 172.622001 · 342 |
| Five-bit reversal | 9.152336 · 2 | 43.703173 · 22 | 119.837620 · 223 |
| Marked integers from 1 | 5.566144 · 4 | 20.143794 · 44 | 42.227314 · 435 |
| Marked integers from 2 | 5.481108 · 4 | 21.966761 · 44 | 40.069762 · 524 ∣ 447 |
| Hexagonal | 7.908786 · 3 | 39.674370 · 33 | 129.314387 · 324 |
| Triangular | 5.930725 · 3 | 18.498187 · 44 | 41.419138 · 423 |

With no further backwards jump there is [a uniform ceiling on every finite board](campaign54_pathfront.md). With this public schedule the log price grows linearly in the number of blocks. Conditioning on **a particular** initial site changes neither rate. On the line with unsigned distances every column has rate $2\cos(\pi/33)$, attained by $1$ followed by $b-1$ zeros. The forward steps on a line are partial shifts of norm at most one. For each positive unrestricted distance the graph is a union of paths on arithmetic progressions. A path on $k$ vertices has eigenvectors with coordinates $\sin(ij\pi/(k+1))$ for $j=1,\ldots,k$ and eigenvalues $2\cos(j\pi/(k+1))$ by the angle addition formula. The maximum absolute value increases with $k$. Distance one attains $k=32$.

## Upper and lower certificates

Let $A_r(i,j)$ indicate distance $r$ and let $T_r$ restrict this matrix to $i\le j$, including $A_0=T_0=I$. One block acts by $A_{r_1}T_{r_2}\cdots T_{r_b}$. Concatenation is matrix multiplication. Applying the product to $\mathbf1$ gives all counts by starting site.

For **one step**, symmetry makes the largest absolute eigenvalue an upper bound on the Euclidean norm with equality. For a nonnegative symmetric matrix the greatest eigenvalue bounds the magnitude of the least by replacing a unit vector by its componentwise absolute value in the quadratic form. For the winning letter the characteristic polynomial is factored and its largest real root isolated. For each other letter $M$ an integer power $j$ satisfies $\max M^j\mathbf1<c^j$, where $c$ is the downward endpoint for the winner, possibly equal to it. This bounds every eigenvalue by applying the row sum bound to an eigenvector at its largest absolute coordinate. The induced norm bound multiplies over every word.

For longer blocks the alphabetical order of the matrices matters. Write $H$ for the product over one proposed period $w$ of $d$ blocks, $h=bd$. Let $\lambda>1$ be the isolated root in the archive and $\mu=\lambda^{1/h}$. We certify the following two facts.

1. There is a nonnegative vector $v$ of maximum entry 1 with $Hv=\lambda v$.
2. There are $b$ finite lists of nonnegative vector bounds, one per phase. In each list every coordinate is positive in at least one member. For each allowed step $M$ from phase $k$, and each bound $u$ there, **some** bound $u'$ at the next phase satisfies $Mu\le\mu u'$ componentwise. Read steps from right to left when acting on columns.

For the lower bound $H^a\mathbf1\ge\lambda^a v$. From any specified site take one initial block with the jump to a maximizing coordinate and all other moves zero. Fill any spare blocks with zeros. For the upper bound a fixed multiple of the sum of the initial bounds dominates $\mathbf1$. Each term in that sum stays under $\mu$ times a next bound at each step. The lists are finite and independent of $m$. Hence $L_m=\Theta(\lambda^{m/d})$, proving existence of the stated limit. The same lower argument for a symmetric winner can use a maximizing nonnegative eigenvector from the quadratic form.

### Checking the two facts

* Compute $\operatorname{adj}(\lambda I-H)\mathbf1$ from the characteristic coefficients by polynomial division. Multiply the identity $(xI-H)\operatorname{adj}(xI-H)=\det(xI-H)I$ by $\mathbf1$. Comparing powers gives the recurrence in [the checker](fiftyfour/_radiusproof.py), including its vanishing last remainder. Reduce each coordinate polynomial modulo the irreducible factor of $\lambda$. At the isolated root interval evaluate with outward rounding in units of $10^{-96}$, testing nonnegativity and a strictly positive maximum. This gives fact 1 after normalization.
* Start with $v$ and form its next $h-1$ images following the proposed period backwards, dividing by $\mu$ at each step. Each is a bound at the appropriate phase. The $h$ designated transitions are **exact**, including the return to $v$ by fact 1. Treating them as ordinary rounded images would keep adding error on the critical cycle. For other outgoing steps we enclose the normalized vectors between grid vectors, spacing $10^{-8}$, by taking the unnormalized partial products and enclosing the powers of $\mu$ by integer roots.
* Apply each other step to the upper grid vector. Divide by a positive lower bound for $\mu$ with denominator $10^6$ and round **up** to the grid. A covering bound may be an additional grid vector or the lower grid enclosure of a designated vector. Generate more grid vectors by the same rule, deleting duplicates and dominated vectors. This construction may fail to close on a different board.
* After construction recompute all the required inequalities. A [bitmap index](fiftyfour/radiusorder.cpp) discards impossible comparisons. Each accepted domination is checked on all 32 integer coordinates. The grid entries before propagation are checked below $10^{11}$ so that $32\cdot10^{11}\cdot10^6+32\cdot10^6<2^{63}$. The algebraic operations use integers of unrestricted size. The final systems for lengths two and three together have 119,766 extra vectors, 38 exact transitions and 1,434,628 other image tests. The archive gives the actual ray bounds, construction sizes, separate digests for every phase and the commands' input words. This is a regenerable computation. A digest alone does not certify coverage.

Finally, on the second marked placement the characteristic polynomial for the constant triple $(4,3,7)$ gives $34.8403765459098155<\lambda<34.8403765459098156$. It is itself the best constant triple. For every one of the other $12^3-1$ triples a power of order at most 21 has maximum row sum strictly below the corresponding power of 34. This comparison checks the fixed-block restriction directly. Choosing high one-step scores or following a short beam of partial paths gave unreliable candidates in exploratory work. Only the closed inequalities support the all-transcript conclusion.

The reversal equality has a direct check at **every** block length. Reversing the path reverses all order constraints when the labels are reversed too. In a cyclic product reverse the word and shift it until the unrestricted letter starts a block. Transposition and simultaneous permutation preserve the spectrum. Cyclic shifts preserve the nonzero spectrum because $ABx=\eta x$, $\eta\ne0$, implies $Bx\ne0$ and $BA(Bx)=\eta Bx$. For arbitrary finite words, cutting off at most one partial block at each end changes the upper bounds by only a constant at fixed $b$. Thus the unrestricted exponential rates agree under reversal even when the finite lists from one fixed starting point differ. A general permutation of labels can change the order relation, as the five-bit reversal shows.
