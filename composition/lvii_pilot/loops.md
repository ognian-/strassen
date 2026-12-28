# What can a bounded number of loops tell apart?

[Return-calendar assessment](../campaign57_calendar.md) · [Fixed controls](returns_contract.md) · [Finite checks](loops.py)

Consider a **yes-or-no** question. Each point variable is assigned a first-return layer on a supplied cyclic grid. Each gate says $x+y=z$ with three distinct incident variables. A zero is a point in the identity layer. Independent occurrences of zero can use fresh leaves. An equality or a change of sign can therefore be written with a single extra gate. All points are existentially quantified. No point is pinned except zero. An observer gets feasibility, with no count or intermediate records.

Use the bipartite graph of variables and gates. A connected component with $e$ edges and $v$ vertices costs $e-v+1$ independent cycles. Charge the largest component for a collection of separate tests. In particular the following lower bound also holds when **total** cycles are charged. Replacing a repeated input by an equal copy adds three vertices and three edges, leaving the cost unchanged from counting the two incidences separately. Hidden equality wires must be included.

## An axis exchange theorem

Suppose no component costs more than $b\ge1$. On a complete grid, exchanging two prime axes of the same height preserves the answers to **every** such question if both primes exceed

\[
                       \max(3,\,2^{b-1}+1).
\]

For a forest every exchange of equal-height odd axes works. On a prime layer $E_p$ with $p\ge5$, a diagram separating it from a larger prime layer therefore needs at least
\[
                    1+\lceil\log_2(p-1)\rceil
\]
independent cycles in one component. The conclusion applies to arbitrarily long diagrams. The restriction on independent cycles is essential. Two externally counted points or a pinned generator with access to a clock would change the experiment.

For a matching upper bound in many small cases, use a prescribed addition chain ending at $p$. Apply its instructions to one point $x$ of the candidate atom. Put the intermediate multiples on that atom and the last on the identity. Before the last sum every multiple is strictly between zero and $p$. The last sum vanishes at $p$ and cannot vanish on any other prime atom. Each step adds a gate and a result variable with three incidences, costing one cycle. A binary chain gives at most $2\lfloor\log_2 p\rfloor$ cycles.

| Atom to separate from any larger one | Necessary cycles | Multiples giving that cost |
|---:|---:|---|
| 2 | 0 | No output on the atom when adding two independent inputs from it |
| 3 | 1 | Three nonzero variables with all three pairwise differences on the atom. This fails at 3 and succeeds above 3 |
| 5 | 3 | 1, 2, 4, 5 |
| 7 | 4 | 1, 2, 4, 6, 7 |
| 11 | 5 | 1, 2, 3, 5, 10, 11 |
| 13 | 5 | 1, 2, 3, 6, 12, 13 |
| 17 | 5 | 1, 2, 4, 8, 16, 17 |
| 19 | 6 | 1, 2, 3, 6, 9, 18, 19 |
| 23 | 6 | 1, 2, 3, 5, 10, 20, 23 |

Thus **two cycles cannot expose the 5–7 swap on the 70-clock, and three suffice**. On the 60-clock the 3–5 swap already fails on a triangle. This is a distinction between the diagrams themselves, independent of how much time a verifier spends producing their truth tables.

The leading constant is also determined. For large $p$ take a block of $k=\lfloor\frac12\log_2\log_2 p\rfloor$ bits. Pay at most $2^k$ additions for all small multiples below $2^k$. Reading the blocks of the prescribed integer from the leading block costs at most $\log_2 p$ doublings and $\lceil(\log_2 p+1)/k\rceil$ extra sums. Omit redundant computations or give them fresh equal copies. This gives $(1+o(1))\log_2 p$ cycles. It prices a test designed for a specified atom. It makes no prediction of where the next prime occurs.

## Proof, part 1. Which determinants can occur?

Write $M$ for the matrix of the homogeneous signed equations, one row per gate. Take any square submatrix of one component and its bipartite support. The dimension $r$ of the binary cycle space is at most $b$ by deletion. Indeed every choice on the edges outside a spanning forest has exactly one even-degree completion in the forest, obtained by clearing leaves. If no perfect matching exists the determinant is zero. Otherwise fix a matching $D$. Every other matching differs from $D$ by a cycle vector, so the absolute determinant is at most $2^r$.

**For an odd determinant and $r\ge1$ this improves to $2^{r-1}+1$.** At each vertex, label the edges outside $D$ by their linear coordinate forms on the cycle space. A vector gives another matching precisely if it never takes value one on two such edges at one vertex. Indeed even parity then toggles the matched edge exactly when one other edge is toggled. The forbidden sets have equations $f=g=1$ with $f,g$ linear. Ignore empty sets. The number of allowed vectors is odd, by reduction of the determinant modulo two. Hence the forms in these restrictions span the dual space. Otherwise a nonzero common kernel vector would pair the allowed vectors without fixed points.

Keep adding restrictions that increase the span until it has dimension $r$. We may ignore the rest for an upper bound. In dimension $j$ count the possible assignments on a basis of the span. We claim at most $2^{j-1}+1$ survive for $j\ge1$.

* The first restriction permits either one assignment on one bit or three on two bits.
* Two new dimensions give three choices per survivor. From $j\ge2$ the inequality $3(2^{j-1}+1)\le 2^{j+1}+1$ suffices. From dimension one the first restriction left at most one assignment.
* For one new dimension, a restriction of rank one permits one extension. For rank two, exactly one old linear bit selects whether one or two extensions are allowed. The old bit is nonzero as a linear form, hence at most $2^{j-1}$ old assignments have the extra choice. The new count is at most $2^j+1$.

This proves the claim. In dimension zero there is at most one matching. A nonzero minor divisible by a prime $p>2^{b-1}+1$ would have absolute value at least $p$ and less than $2p$, so its absolute value would be the odd prime $p$ itself. This contradicts the improved bound. Thus all nonzero minors are units at every prime in the theorem. This part treats ranks. Requiring points to be nonzero needs a second argument.

## Proof, part 2. Simultaneous nonzero requirements

Take any subset of the columns, over a field $\mathbb F_p$ in the stated range. We prove that the kernel contains a vector nonzero on **all** coordinates that are individually capable of being nonzero.

Delete coordinates identically zero on the kernel. A one-term row would force another such coordinate. Contract a two-term row by substituting equality up to sign. Count parallel incidences after substitution. A two-term row using the same variable twice either disappears or forces zero, since $p$ is odd. Discard empty rows. All remaining equations have three terms. A row with at least two leaf variables can be put aside. On reversing this operation, two nonzero elements can be chosen to sum to any required value. Isolated variables can be chosen freely. Repeat until each remaining row has at most one leaf. These operations do not increase the cycle count.

If a row has one leaf, solve for it and require the signed sum of the other two variables to be nonzero. Draw this condition as an edge, counting a loop twice at its vertex. The resulting graph has variable vertices, three-valent equation vertices, and these extra edges. Every variable has degree at least two. Work in a connected component of cycle count $c\le b$. If $t$ is the number of three-valent equations, the degree sum gives

\[
                 t+\sum_{\text{variables }i}(\deg i-2)=2c-2.
\]

Temporarily remove the extra edges. Work in each connected group of remaining equations and variables, including single variables as groups. Let $u$ count its equations, $v$ its variables, $d$ its internal extra edges and $f$ its extra edges to other groups. Connectivity and the preceding budget imply
\[
 v\le 2u+1,\qquad
 2d+f\le 2v+2c-2-t-3u\le 2c-(t-u).
\]
In particular $d\le c$. Every coordinate and every internal edge form is a nonzero functional on the linear solution space of the group. For an edge this follows because the deleted leaf was individually capable of being nonzero.

Choose a basis of coordinate functionals on that space. Its size $k$ is at least $v-u$. Assign the basis independent uniform **nonzero** values. This leaves $v-k+d\le u+d\le 3c-2$ requirements. Each fails with probability at most $1/(p-1)$ by fixing all but one contributing value. Thus there is a solution if $u+d<p-1$. This covers $c=1$ and all $c\ge5$, since then $3c-2<2^{c-1}$. It also covers most smaller cases.

Here are the small cases in full.

* For $c=2,3,4$ the smallest possible primes are respectively $5,7,11$. The sole cases with $u+d\ge p-1$ have $(c,u,d)$ equal to $(2,2,2)$, $(3,3,3)$, $(3,4,2)$, $(3,4,3)$ or $(4,6,4)$. This follows from $u\le t\le2c-2$ and $d\le c$.
* Except for $(3,4,2)$, the bounds on $2d+f$ force $v=2u+1$. The group is a tree. Start at a nonzero variable. Each next equation has two new variables. Choose the first and solve for the second. Avoiding zeros costs at most two field values. Every internal edge just completed excludes at most one more value. For an edge between the new variables, substitution gives either a linear form with nonzero slope or a nonzero multiple of the parent. A loop is automatically satisfied since its form is nonzero. There are at most $d$ such exclusions, and $2+d<p$ in these cases.
* For $(3,4,2)$ we have $v\ge8$, so $k\ge4$. Only equality in the probability bound at $p=7$ could cover all choices. Equality would require six disjoint failure events of probability $1/6$ each. A linear form on nonzero independent values attains this probability only with exactly two contributing coordinates. One term never vanishes. With three or more, the other terms can sum to zero with positive probability, precluding a nonzero last choice. Conditions on two different pairs of coordinates can hold simultaneously, by assigning the shared coordinate first if there is one. Hence all six would use the same pair. In particular every nonbasis variable would depend on just this pair. Varying any other basis coordinate alone would then put its coordinate vector in the kernel. This is impossible in a connected group with equations, since each variable occurs in a row with nonzero net coefficient. A cancelling pair in a three-term row would force its third term to zero.

Finally scale each group's solution by a nonzero scalar. Each edge to a previously scaled group excludes one value. We have $f\le2c\le p-1$. In the equality case at most one group could need all those exclusions. If $t>0$ it must contain all $t$ equations. If $t=0$ it is a single vertex using the entire positive excess $2c-2$ (equality can only occur at $c=2,3$). Scale that group first. All subsequent groups have an available scalar. Reverse the eliminations to finish the simultaneous assertion.

## Proof, part 3. Lift through the entire prime axis

On a primary clock of order $p^h$ a requested point of order $p^e$ has valuation $h-e$, with $h$ denoting the zero point. For each $j<h$ retain the columns whose valuations are at most $j$ and call the valuation-$j$ columns new. The criterion is that **each new coordinate individually can be nonzero in the kernel of this retained matrix modulo $p$**.

For necessity pivot first on the earlier columns over the rationals integral at $p$. Their rank and a unit pivot minor are available by part 1. In the rows left after clearing them, divide the congruence by $p^j$ and reduce modulo $p$. This puts the new leading values in the projected kernel. The pivot rows can be filled by earlier coordinates, giving a kernel vector of the retained matrix. For sufficiency choose a vector simultaneously nonzero on the new coordinates by part 2. Lift it to an exact kernel vector over the same local ring by keeping free entries and solving with a unit pivot minor. Extend by zeros on later coordinates, multiply by $p^j$ and sum over $j$. The first nonzero digit of each required coordinate is unchanged. Reduce the result modulo $p^h$.

Individual nonvanishing means that deleting that column leaves the rank unchanged. All these ranks agree at the primes under consideration by part 1. Thus the local answer only uses the requested levels on that axis. Combining independent projections by the Chinese remainder theorem proves the exchange. For forests the one-variable gluing calculation in [LVI](../campaign56_incidencejoins.md) reduces feasibility to the single-gate table, which treats all odd axes alike.

This proof concerns homogeneous signed addition and prescribed layers. Quantifying over a chosen external point, comparing counts, reading dates or using a multiplication gate on point coordinates would require a separate analysis.

## What was checked independently?

The [small enumerations](loops.py) and [tests](../../test_composition57_calendar.py) are checks of the proof and its limits.

* Among the 4,096 four-by-four binary supports with the diagonal present, 1,688 have an odd number of perfect matchings. At cycle counts 2 and 3 the respective maxima are 3 and 5. The census includes supports with more than three entries in a row. The explicit upper witnesses in the first table use actual three-slot gates and a separate zero leaf for each copy.
* In the tight seven-element case $(c,u,d)=(3,4,2)$ only $v=8$ needs a check beyond trees. Every variable has degree two in the core. Four variables each connect two row occurrences and four have one row occurrence and one inequality. Enumerating connected four-edge multigraphs on the four rows, then the three pairings of remaining slots, gives 261 patterns with multiplicity. There are 2,088 signed patterns after fixing three signs on a spanning tree. Exactly 1,656 allow every required coordinate individually, and all 1,656 admit simultaneous witnesses. In a separate calculation with no row-sign normalization, match the sums from the four shared variables directly to the negatives of the sums from the four leaves. Of 16,704 patterns, 13,248 succeed, exactly eight times the normalized count.
* Use the two-cycle diagram with slots $(x,y,x+y,2x+y,x+2y)$ on the grid of order $p^2$. Direct point enumeration and the individual-coordinate criterion agree on all $3^5$ order prescriptions at five and seven, with 18 feasible prescriptions on each. An exploratory assertion that the criterion still supplied a necessary condition at three failed. At three there are 14 feasible prescriptions, **two false negatives and three false positives**. For example $x=1,y=7$ in ninths gives orders $(9,9,9,1,3)$, missed by the criterion. Forcing both last entries to vanish would imply $3x=0$, so $(9,9,9,1,1)$ is a false positive. The reduced system at three loses that distinction. On the first-return layer of order three all five coordinates can separately be nonzero but cannot do so together. This clock violates the field-size and minor hypotheses.
