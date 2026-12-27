# LV · A finite board with three ways to disclose a centre

[Prediction](fiftyfive/turnboard_plan.md) · [LIV rings](campaign54_rings.md) · [LIV turns](campaign54_corners.md) · [Replay](fiftyfive/turnboard.py) · [Certificates](fiftyfive/_turnboard.json) · [Counts and paths](../artifacts/campaign55/turnboard.json) · [Checks](../test_composition55_turnboard.py)

**On the first 625 sites, jump four takes between 38 and 42 names.** Repeating the question independently and following a single increasing path have different prices already at two jumps. The former needs eleven bits and the latter ten in a fixed length binary message. In both tests the reader alone sees the initial centre.

A 92-site restriction of this same board gives a sharper separation. It requires exactly 38 names for one jump. With separate centres arriving at the reader in order, even a requirement to answer each question before seeing the next centre permits 1,437 names for two independent jumps instead of $38^2=1,444$. The exact base under this deadline is $189/5$. The sender sees the whole destination word before sending one message.

## The finite geometry

Use zero-based indices $0,\ldots,624$ in all certificates. The site $P_j$ is at physical label $j+1$ on the east-first anticlockwise square spiral starting at the origin. Put
$$
 T_i=\{j>i:\|P_j-P_i\|_\infty=4\}.
$$
The sender knows $j$ and the reader knows $i$. A pair of destinations conflicts when it belongs to a common list $T_i$. These pairs form a graph $G$ on the reachable destinations. Every list must receive distinct names, so the exact scalar price is its chromatic number. The finite board has 621 nonempty lists, largest size 32, with 609 reachable destinations and 36,322 conflict edges. Each reachable destination has a conflict here. All first rings, turns, equal ring numbers and the final seam retain the original chronological order. A second construction walks legs of lengths $1,1,2,2,\ldots$ and checks every pair of indices directly.

The certificate named **one** assigns names 0 through 41. It came from merging colours of a 43-name assignment and repeatedly repairing conflicts by local changes with a temporary ban on undoing recent moves. Every list is checked afresh. We did not reach 41 or the targeted 38. Bounded repair, Boolean completion tests and restrictions to rotation patterns supply no exclusion. A separate [integral readout](campaign54_shellbasis.md) has dimension 32 for this jump by using two contributions per destination. Dimension and single-name cost measure different resources.

## A lower bound which survives arbitrary joint encoding

Give the reader all $n$ centres at once. Each independent pair $(i,j)$ with $j\in T_i$ is possible at every position. Distinct destination words conflict exactly when their letters are equal or adjacent in **every** coordinate. Let $a_n$ be the resulting minimum number of names and $\rho$ its limiting $n$th root. Concatenation gives $a_{m+n}\le a_m a_n$ and the limit equals the infimum by dividing lengths into equal blocks with bounded remainder.

The integer symmetric matrix $W$ in **joint_upper** is stored as the row-major upper triangle on the 92 vertices **joint_sites**. It has 6,124 nonzero entries counting both triangles. The off-diagonal support lies in the actual edges. We obtain
$$
 \gamma=\frac{\mathbf1^tW\mathbf1}{\operatorname{tr}W}
 =\frac{18509278690684}{500050139999}
 =37.0148455\ldots,\qquad
 \lceil\gamma^n\rceil\le a_n\le 42^n .
$$
This improves the previous lower base $37+36/767305$. The exact first exponent giving $\gamma^n\ge 2\cdot37^n$ is 1,728. This compares real lower bounds before bit rounding.

To check positivity, at dimension $s$ write the matrix in blocks with first diagonal pivot $p$, first column below it $b$ and remaining block $D$. Require $p>0$ and recurse on
$$
 D-\left\lfloor bb^t/p\right\rfloor-sI.
$$
Floors are entrywise. The true Schur complement exceeds the new matrix by $sI$ minus a symmetric array with entries in $[0,1)$, positive definite by strict diagonal dominance. Every pivot passes, the smallest being 387,535. A second test verifies the exact leading principal minors by fraction-free elimination. Numerical projections alternating edge support and trace normalization with positive spectral truncation helped locate the support and candidate entries. The proof uses only the stored integers.

For any proper colouring, sum Gram vectors within each colour. Their orthogonality there makes the sum of the squared norms of these colour totals equal to the trace. Cauchy's inequality on the totals now gives the lower bound by their squared total norm divided by that trace. Apply this to $W^{\otimes n}$. Its support still respects the conflicts and its ratio is $\gamma^n$. Restricting destinations preserves every admissible centre for each retained letter.

## Turn the obstruction into an encoder

Keep all centres but allow only the 92 destinations $U$ supporting $W$. Write $b(k)$ for the minimum palette size when every destination needs $k$ distinct names and adjacent destinations must use disjoint sets. Then
$$
                    b(k)=\lceil 189k/5\rceil=38k-\lfloor k/5\rfloor.
$$
In particular $\chi(G[U])=38$ and the fractional chromatic number is $189/5$.

* The 92 integer weights **dual** sum to 189. Among the 78 positive entries every independent set has weight at most five. The replay evaluates the maximum by branching on the least included vertex, keeping only later non-neighbours. The second test generates the positive independent subsets by size. Thus $b$ names can carry weight at most $5b$, while the demand is $189k$. Dividing the weights by five also gives a fractional lower bound.
* **support_names** gives a proper 38-colouring. The entries of **cover** are independent sets of local indices into $U$, each with a multiplicity. There are 189 sets counting repetitions. Each site belongs to at least five. Trim surplus occurrences to get five names each, or give each set weight $1/5$ for a fractional cover. For $k=5q+r$ use $q$ copies of the 189 names and $r$ copies of the 38 names. The integer price matches the lower bound.

There is an operational reason to compute the whole function $b$. Suppose the reader learns the centres one by one and must output each corresponding destination before the next centre. Keep the sender informed of all destinations and none of the centres. For an independent word of length $n$ write $d_n$ for the least message alphabet. Then
$$
                       d_0=1,\qquad d_n=b(d_{n-1}).
$$
Indeed, the set of messages possible after fixing a first destination has at least $d_{n-1}$ elements. Fix any legal first centre for that letter to get a suffix protocol. First destinations in conflict must have disjoint sets, since the same first centre could be given for either with no further information yet. Conversely choose these disjoint palettes, ordering each one. The suffix message selects an entry of the first letter's palette. The reader learns the first letter from its centre and the entry, and the entry's index gives the suffix message.

This recurrence works for any finite list system with independently repeatable queries. Its root limit is the fractional chromatic number $f$. An optimal fractional colouring exists with rational weights by finite linear programming. Clearing denominators gives $b(t)=tf$ for some positive integer $t$, trimming surplus as above. Bundling in groups of $t$ gives $fk\le b(k)\le fk+O(1)$. Iteration proves the assertion, including $f=1$ by a linear upper bound. For the full board the same reasoning gives a deadline base of at least $189/5$ by restriction. The unrestricted joint lower bound proved above remains $\gamma$.

On $U$ the first five prices are $38,1437,54319,2053259,77613191$. The first whole fixed bit saved against an optimally packed string of scalar names occurs at length 29, with 152 bits against 153. For two letters the replay checks all palettes explicitly. The exact deadline solution also upper bounds the unrestricted joint price on $U$, whose base therefore lies in $[\gamma,189/5]$. The fractional lower bound uses the deadline and does not automatically pass to simultaneous disclosure. Whether joint encoding beats scalar repetition on the **full** board remains open.

## A single increasing path

Now the reader sees only the initial centre, and the next centre is the previous destination. All jumps still have length four. Use one message for the full path with $m$ jumps. If the centre $i$ is known to both parties the exact count is
$$
                 v_i(0)=1,\qquad v_i(m)=\sum_{j\in T_i} v_j(m-1).
$$
When only the reader knows the initial centre, each reachable head $j$ requires $v_j(m-1)$ distinct names for the different suffixes. Two such palettes must be disjoint precisely when their heads conflict. This weighted colouring gives the exact optimization problem. It is the same palette construction as for the deadline, with a different demand at every vertex because the future centre is determined.

| Jumps | From the origin | Largest list of paths | Reader alone knows the start |
|---:|---:|---:|---:|
| 1 | 32 | 32 | 38–42 |
| 2 | 704 | 704 | 704–714 |
| 3 | 13,164 | 13,164 | 13,219–19,621 |
| 4 | 113,634 | 119,762 | 144,447–234,115 |
| 135 | 0 | 377,515,580 | 377,572,702 |
| 136 | 0 | 71,143,254 | 71,143,254 |
| 137 | 0 | 7,911,397 | 7,911,397 |
| 138 | 0 | 371,293 | 371,293 |

Each weighted clique gives a lower bound. Conversely use one block per scalar name of **one**, taking the largest demand among its users. At two jumps the certificate **two_hex** improves this. Bit $u$ is set when name $u$ belongs to the head's palette. Assign the bits in increasing order to the chronologically sorted successors. The table was found by greedily assigning congested vertices first and reinstating light vertices in reverse deletion order. Its listwise disjointness and exact demands are checked directly. Thus a single two-jump path needs ten fixed bits. For two independent queries the bounds $\lceil\gamma^2\rceil=1371$ and $42^2=1764$ give eleven fixed bits.

At lengths 135 through 138 retain the positive-demand heads. Every component of the **nonconflict** graph is an isolated vertex or complete bipartite graph. Within each side every pair conflicts, across sides all palettes can be reused, and distinct components require disjoint names. Sum the larger side demand in each component to get the exact price. At length 135 the excess over a single list is 57,122. Independent weighted clique enumeration confirms the four lower bounds.

The largest list peaks at 1,760,953,040,105,238 paths of length 61. The last possible length from the origin is 132. No initial centre allows 139 jumps. The archived rows give length, origin count, maximum list, lower and upper price for every positive length. As in the [LIV path ceiling](campaign54_pathfront.md), strict chronological motion on a fixed board has a finite horizon. The independent repetition rate does not describe that motion.

## Remaining test

Try to extend the fivefold palette beyond the 92 sites while keeping the actual lists through the seam. A new weighted obstruction exceeding 189 at independent weight five would refute that extension. For simultaneous disclosure a direct test is whether two independent queries on the 92 sites can use 1,436 names. Such a code would locate an advantage from early knowledge of the second centre. All results here price finite names, leaving computation and storage of assignments separate.
