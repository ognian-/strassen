# Three prices for changing a question tree

[Rules and controls](campaign53_renewals.md) · [Unrestricted solver](fiftyfour/changes.cpp) · [Original answer sets](fiftyfour/_warmplans.py) · [Continuous regions](../artifacts/campaign54/feeplanes.json) · [Independent replay](fiftyfour/heatcheck.py)

On game 14 keep the original height limit 18, the four questions, the delayed first reset, quota three, 162 candidates, one-reset certificates and the whole-set terminal requirement. Denote the nonnegative fees in order by $(R,W,P)$ for release, waiver and preload. Replace the common exception charge at a node by $rR+wW+pP$, with a charge for **each** extra flag on a preload. Minimize the number of exceptions summed over the entire reachable tree under a bound on total marks. Price the path to each leaf separately, sharing charges above a branch. An impossible minimum is $+\infty$.

## Exact strict advantage on unrestricted trees

A mixed rule beats every pure rule at the same fees **only at a two-mark allowance**. The following two regions give the whole advantage, including all endpoint conventions.

* **Four edits** if $R>0$, $10/3<W\le6$ and either $R\le1$ or $P=0$.
* **Five edits** outside the first region if $R>0$, $5<W\le6$ and either $R\le2$ or $P\le1$.

The best pure rule in these regions is waiver. It costs five through $W=5$ and six above five. Release alone requires $R=0$ to reach two marks. Preload alone cannot reach two marks even for free. In particular there is **no** strict gain against three simultaneously feasible pure competitors. That last result holds for the restricted trees below too. If one counts an improvement only when all three pure competitors work, the answer is negative over the full orthant.

Ordered by maximum fee, then total, then lexicographically, the first nonnegative integer triple on unrestricted trees is $(1,4,0)$. Requiring every fee positive gives $(1,4,1)$. In the continuum the infimum of the maximum fee is $10/3$ and it is not attained. At $(1,6,1)$ the saving reaches two edits. The equal-fee line never enters the strict regions, consistent with LIII.

One [attaining tree](../artifacts/campaign54/changes.json) is row 189, counting from zero in the second array. The first instruction 3138 asks mask 784 and keeps 2. Release after answers $(0,1)$ and $(1,1)$, on masks 258 and 276. Waive after $(2,2)$ and $(3,0)$, on masks 4 and 1. Its height is
$$
 \max(12+W,\ 17+R,\ 18).
$$
The only two marks occur after $(2,0)$ and $(2,1)$. Row 190 uses a preload in place of each release, giving height $\max(12+W,18+P)$. The placement on different branches explains why adding the two prices would miss this saving.

## Restrictions change which mixtures help

Use the original masks, or preserve the exact sets of candidates at the children, or allow the entire tree to change. Within the middle case we also retained the narrower LIII rule that permits only deleting the compulsory digit from a mask. For every replacement, order the subtrees by the new count answers and recompute all later resets and quota payments.

| Legal changes | Mark allowances with a strict advantage over pure rules | First integer triple for each such allowance, in order |
| --- | --- | --- |
| Fixed masks, change retentions | None | None |
| Same child sets, only the one-digit deletion | 1, 2, 3 | $(1,0,0)$, $(1,0,0)$, $(1,2,0)$ |
| Same child sets, any legal mask | 0, 1, 2, 3 | $(1,1,0)$, $(1,1,0)$, $(1,2,0)$, $(1,3,0)$ |
| All legal trees | 2 | $(1,4,0)$ |

With arbitrary masks preserving the groups, the zero-mark advantage is exactly
$$
 R>0,\quad 1/2<W\le1,\quad W+\min(R,P)\le2.
$$
Seven changes suffice, against eight waivers. At $(1,1,1)$ even equal fees give a strict improvement under this restriction.

With just the designated deletion and one mark, **all three kinds** are necessary for the optimum exactly when
$$
 R>0,\quad R+W>2,\quad W+P\le2,\qquad
 \left(R\le1\quad\text{or}\quad (R\le2,\ R+W\le3,\ P>1)\right).
$$
At $(3/4,3/2,1/4)$ seven edits beat the best two-type price of nine. At $(7/4,1/2,5/4)$ nine edits work and every two-type rule fails. The other three tree classes never require all three types in a single optimum. Permission to choose between different two-type policies after observing prices is important here.

## What has to be disclosed?

There are two different information questions.

### May an exceptional action be taken after the game's disclosure?

The inherited disclosure splits the tree into two games without spending a question. Test bans on each edit separately before and after the split. For unrestricted trees a waiver **after** disclosure is indispensable to the optimum precisely on these regions.

| Mark allowance | Fees where the ban changes the answer |
| ---: | --- |
| 0 or 1 | $R>0$ and $10/3<W\le11/3$ |
| 2 | $R>2,\ P>1,\ 10/3<W\le6$ |
| 3 through 6 | None |

In this table banning all edits after disclosure gives the same answer as banning just late waivers. At every fee the optimal value can be attained without a late release or a late preload. The following are the unique smallest permission lists sufficient **uniformly** over fees. The first three letters refer to permissions before disclosure. Lowercase $w$ permits a waiver afterwards. At six marks all lists are empty.

| Class | 0 marks | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- | --- |
| Fixed | R | R | R | R | RP | RP |
| Deletion | R | RPw | RPw | RWPw | RWP | RWP |
| Same groups | RWPw | RWPw | RWPw | RWPw | RWP | RWP |
| Unrestricted | RWw | RWw | RWPw | RWP | RWP | RWP |

This distinguishes having a permission somewhere in the program from needing it in a revealed branch. Each named permission has a fee witness forcing it, and every row of permissions is also sufficient jointly.

### Can a reader tell what edit was just charged?

Suppose a monitor sees the executed instruction $(x,k)$ at each read and the public depth. It must report the three exception counts for that read, with only its saved state from the past. It must work across all legal trees at height at most 18 and at most six marks, including the zero-fee controls. It does not get a pointer to a particular chosen program.

A release is local. For a preload keep the previous two-bit warm mask, initially 1. For a waiver at the second question remember whether the first question omitted the compulsory digit. The first two reads are disjoint, so by the third question there has always been an omission. From then on the quota is due at each read. This gives **eight states after question one and four each after questions two and three**.

All these counts are sharp. After first mask 512 or 784, keep any of 0 through 3 and take answer zero. The same next question, mask 4 with retention 1 or 2, tests the corresponding bit's previous warmth. Its waiver also tells whether the first mask was 512. The pair of responses distinguishes the eight histories. For the later two cuts, the same two choices of retention on mask 144 after $(2,1)$ and on mask 1 after $(1,1,0)$ distinguish the four possible warm masks. The [32 complete trees](../artifacts/campaign54/editmonitor.json) meet the height and mark caps. These are witnesses of legality. The lower bound does not require each of these trees to minimize exceptions.

## Why the comparisons cover all prices

At a subtree store total marks, total exceptions, separate before/after permission bits, a complete preorder program and undominated path vectors $(b,r,w,p)$. A vector has physical base charge $b$ including marks and describes height $b+rR+wW+pP$. Merge different children by adding **counts**, taking the union of permissions and taking the union of path vectors. Add the common question's path vector to each resulting vector. Drop a path only when another is at least as large in all four entries. For a fixed incoming physical state, a plan can be discarded if another uses no more marks or exceptions, has a subset of its permissions, and each path of the other is bounded by some path of the discarded one. These comparisons persist under attaching any parent or sibling. Marks above six and base charges above 18 cannot be repaired by subsequent nonnegative charges.

The [unrestricted continuation](fiftyfour/changes.cpp) uses the [earlier legal-transition and last-question filters](fiftythree/renewals.cpp) at zero numerical fee, then constructs these vectors. A final request can retain exactly the requested flags. Extra flags cannot help a future question there, and releasing them cannot reduce current marks or base cost. Pair tests only reject. Every surviving terminal must satisfy the full action intersection. A ready disclosure with both sides already terminal gives the explicit program $(-2,0,0)$. Tabulating that result directly reduced the number of stored states from 14,007,295 to 3,326,104 in two runs returning identical root plans. For [preserved questions](../artifacts/campaign54/partitions.json), a separate Python recursion tries every allowed replacement among the 1,023 nonempty masks, with every retention.

The four resulting lists have 9, 31, 92 and 510 plans. They suffice for the value under the stated permission restrictions. They need not contain every tied tree. To evaluate one price vector, discard plans exceeding the mark bound or any path inequality, then minimize total edits. Raising a fee above 18 disables the corresponding edit. Clipping each axis at 19 therefore represents the entire nonnegative domain.

For an exact test of strict improvement, fix a mark cap and a candidate with $u$ edits. For pure type $i$ the fees admitting at most $u$ edits are a closed initial interval, possibly empty. Take the largest feasible endpoint over the pure plans, using $-1$ for absence. A mixed plan improves strictly where all three fees strictly exceed those endpoints and all its own path inequalities hold. To test nonemptiness take the lower corner clipped at zero, increasing all coordinates that have a strict lower bound by a common small positive number. Nonnegative slopes make this exact. The least integer point is obtained by rounding **strictly** up, with absent bounds replaced by zero. The [complete fee table](../artifacts/campaign54/feeplanes.json) lists all such regions and the witnessing rows.

For a general ban, subtract a union of competing polyhedra from the candidate's polyhedron. To exclude a competitor require at least one of its inequalities to fail strictly. The [exact recursion](fiftyfour/_warmfees.py) cuts on a competitor covering the current vertex barycenter. It keeps reversed strict inequalities and uses the vertices of the closure. A nonempty bounded closure contains a point satisfying every strict inequality exactly when its vertex barycenter satisfies them all. This covers lower-dimensional faces. An [independent linear arithmetic check](fiftyfour/feeproof.py) tests 310 statements directly on the original lists, including both sides of the claimed region identities. [Direct scaled replay](../artifacts/campaign54/heatcheck.json) verifies 4,915 plan-vertex pairs and 114 extra strict-region witnesses. The 222 earlier prices and controls agree, including the distinction between changing a question and keeping its answer sets.
