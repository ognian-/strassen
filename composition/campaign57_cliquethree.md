# One order maximizes cardinality at every quadratic rank

[Question](fiftyseven/cliquethree.md) · [Earlier two-side calculation](campaign56_eighteenpins.md#the-exceptional-cut) · [Mixed edges](fiftyseven/_triface.py) · [Envelopes](../artifacts/campaign57/cliquethree.json) · [Tests](../test_composition57_cliquethree.py)

Consider the constant, unary and pair indicators on a product of alphabets. Take any $k$ binary positions and up to three further positions with $a\le b\le c$ nondefault letters. Missing positions have capacity zero. **One nested sequence of sets realizes the largest possible number of distinct words at every ordinary rank**, over every field. The capacities and $k$ are unrestricted. A companion result gives the largest possible triangle count at every edge budget on parts of capacities $a,b,c$.

This solves the interaction problem for three large alphabets and gives a case of disclosure at the very last reading. The same unlabelled construction works for every rank. Physical assignments of the resulting words to priced labels still require an extension argument and integer readback.

## The order

Use a vertex for each nondefault letter. Vertices of the same position may never be adjacent. Buy the empty face first. Buy the binary vertices one at a time, each followed by all its edges to earlier vertices. Then grow the remaining parts, choosing a currently smallest nonfull part. For each new vertex proceed in two stages.

1. Buy the vertex and then all its binary edges.
2. Buy its remaining edges one at a time, always choosing the less represented of the other two parts among the neighbours already bought, subject to availability.

Fixed tie choices suffice. After every purchase take the words indexed by **all** current cliques, including the empty one. All prefixes are nested. For the triangle problem use only the last three parts, omitting the cost of vertices.

To see why rank is the right price, retain one indicator per nondefault letter. On any set of words order monomials by degree then lexicographically, keeping independent evaluation vectors. These vectors eventually span every function on the set. Idempotence and exclusion within positions leave only square-free products on distinct positions. If a monomial is dependent on earlier ones then every multiple is dependent, by multiplying its relation and using the monomial order. Thus the retained faces form a down-set of size the number of words. Rank through degree two is one plus the numbers of vertices and edges for a nonempty family. Every retained face must be a clique. Conversely taking all cliques has exactly this rank by restricting to faces of sizes at most two, whose inclusion matrix is unit triangular. This also handles rank zero by the empty family.

## Why the third side changes the price

With three parts and no binary vertices, the first two edges of a three-cycle each buy one edge. The last buys the edge and the triangle. On capacities $(1,1,2)$ the first three edges can close a triangle or leave none, depending on order. Pricing all three faces independently loses this information.

At fixed sizes one can still optimize the third face **after** the first two. Shift vertices within each part into a fixed order. More precisely, for $i$ earlier than $j$ move an edge $jw$ to $iw$ whenever $iw$ is missing, for every such $w$ at once. Each lost clique contains $j$ and omits $i$, and replacing $j$ by $i$ injects it into newly formed cliques. The sum of endpoint indices decreases. After shifting, the neighbours in the first part of the letters in parts two and three are prefixes, with nonincreasing lengths $r_i,s_j$. After paying those two faces, an edge across the other face contributes exactly $\min(r_i,s_j)$ triangles. The largest increments come first. The number of increments at least $d$ is
\[
        |\{i:r_i\ge d\}|\,|\{j:s_j\ge d\}|.
\]
This gives a finite exact calculation independent of the growing-order proof.

## A degree lemma for three arbitrary parts

Write $B_n$ for the complete tripartite graph on $n$ vertices with sizes as equal as the capacities allow. Write $e_n$ for its edge count and $D_n=e_n-e_{n-1}$, the degree of the last inserted vertex. Balancing maximizes both the edge count and the product of the sizes, or of the sizes each increased by one. Indeed moving one vertex from a larger to a smaller available part increases each corresponding two-factor product if the counts differ by at least two. The degrees $D_n$ are nondecreasing. Explicitly
\[
 D_n=\begin{cases}
 n-\lceil n/3\rceil& n\le3a,\\
 a+\lfloor(n-a)/2\rfloor&3a\le n\le a+2b,\\
 a+b& n\ge a+2b .
 \end{cases}
\]
Put $D_0=0$.

**Lemma.** In any tripartite graph with these capacities, at least $n+1$ vertices and fewer than $e_{n+1}$ edges, some vertex has degree $d\le D_n$ and its neighbours span at most
\[
 h(d)=\begin{cases}\lfloor d^2/4\rfloor&d\le2a,\\ a(d-a)&d\ge 2a.\end{cases}
\]
For $d>2a$ the chosen vertex can be taken outside the first part.

* If $n<3a$, put $N=n+1$. For $N=3j$ or $3j+1$, minimum degree at least $D_n+1$ contradicts the total degree bound immediately. For $N=3j+2$ that minimum degree would be $2j+1$. With more than $N$ vertices the degree sum is again too large. With exactly $N$, each part has at most $j+1$ vertices. Both parts of size $j+1$ would have to be adjacent to every vertex outside them. This forces the complete balanced graph. In this range $D_n\le2a$.
* If $3a\le n<a+2b$, write $L=n+1-a$ and $d_0=D_n+1=a+\lceil L/2\rceil$. There are $t\ge L$ vertices outside the first part. If they all have degree at least $d_0$, the edge count is at least $td_0-\lfloor t^2/4\rfloor$, by subtracting the possible double counted edges. Up to $t=2d_0$ this is nondecreasing from a value at least $aL+\lfloor L^2/4\rfloor=e_{n+1}$. Beyond that use $td_0/2>d_0^2\ge e_{n+1}$. A vertex outside the first part has at most $a$ neighbours there and its other neighbours come from just one part.
* For $n\ge a+2b$, some vertex is in the third part and its degree is at most $a+b=D_n$. Again the first part has capacity $a$.

The function $h$ has nondecreasing successive differences. It is attained at every partial insertion of the growing order by balancing the two neighbour counts until the first is full.

## A single induction for the two prices

First consider only triangles. An addition of a vertex with $d$ incident edges costs $d$ and contributes $h(d)$ triangles in the proposed order. At an edge budget $E$ choose the largest $n$ with $e_n\le E$. If $n$ is the total capacity the conclusion is immediate. Ignore isolated vertices. With at most $n$ active vertices the product bound suffices. Otherwise the lemma supplies a positive degree $d\le D_n$. Remove that vertex and apply induction on the edge budget.

The elementary inequality needed here works for blocks of nondecreasing lengths. Every completed block contributes $W(l)$ at length $l$ and every prefix contributes $W(p)$ at length $p$. Assume $W(0)=0$ and successive differences are nondecreasing. At a prefix of length $p$ after a complete block of length $l$, rolling back $q\le l$ purchases removes at least $W(q)$. If $q\le p$ use convexity on the current block. Otherwise the contribution removed is
\[
            W(p)+W(l)-W(l-q+p)\ \ge\ W(q).
\]
Thus removal of the vertex costs at most the gain already present in the last $d$ purchases, using $W=h$. This proves the triangle assertion.

For the rank version first make all binary positions active whenever at least $k$ vertices are present, replacing a large-alphabet vertex by an absent binary one with its entire incidence if necessary. With fewer vertices all may be binary. Now shift edges from any larger-alphabet vertex toward any binary vertex, using the same simultaneous shift and clique injection as above and leaving their mutual edge fixed. No forbidden edge is created at a binary position. In a stable graph, the ends of every mixed edge between the last three parts see all binary vertices. If a mixed edge occurs the binary vertices also form a complete graph, by shifting an edge from a fully adjacent large-alphabet vertex toward a binary one.

A block of $q$ purchases starting with one vertex contributes
\[
 W(0)=0,\qquad
 W(q)=2^{q-1}\quad(1\le q\le k+1),\qquad
 W(k+1+d)=2^k(1+d+h(d)).
\]
These formulas agree at the join and again have nondecreasing differences. For budgets through the first $k+1$ complete vertices the ordinary complete graph bound suffices, up to the number of positions available. Indeed if the budget buys a complete graph on $j$ vertices and a proper part of the next, then a graph on at least $j+1$ vertices has minimum degree at most $j-1$. Otherwise the full next block would fit. Removing a minimum degree vertex loses at most $2^d$ cliques including it. Apply the block inequality with $q=1+d\le j$ and induction, with the one-vertex and empty cases immediate.

Beyond that range, remove any larger-alphabet vertex with only binary neighbours if one exists. Its block costs at most $k+1$ and the same inequality applies. Otherwise the graph is a complete binary graph joined to a tripartite graph. The exact complete budgets are
\[
              C_n=1+k(k+1)/2+(k+1)n+e_n .
\]
Choose the largest $n$ with $C_n$ affordable. With at most $n$ large-alphabet vertices the balanced product bound suffices. With more, the tripartite graph has fewer than $e_{n+1}$ edges. The lemma gives a vertex costing $k+1+d\le k+1+D_n$ and contained in at most $2^k(1+d+h(d))$ cliques. This is precisely the previous-block comparison. Induction on rank completes the proof.

## A check over all budgets and the transfer to a physical decoder

The [calculation](fiftyseven/cliquethree.py) checks all 56 sorted triples of capacities from zero through five. At every edge budget the actual edge list attains the envelope obtained by the two shifted faces and the sorted increments. Including zero through three binary vertices gives 224 boards and 9,688 rank budgets counting rank zero. Compare every prefix against an independent rank envelope. For this calculation after the binary shift, vertices with only binary neighbours can be priced separately. Every remaining binary neighbour must itself be adjacent to every other active binary vertex, since otherwise another shift is possible. Enumerate the binary graph and use just its universal vertices for these neighbourhoods. At fixed degree sum maximize the sum of $2^d$ by taking as many largest allowed neighbourhoods as possible, at most one partial neighbourhood and the rest empty. The implementation charges the binary edges even when there are no mixed edges. The old four-binary control $(0,3,5)$ reproduces the [LVI envelope](campaign56_eighteenpins.md#the-exceptional-cut).

The return to the decoder uses three strips with partition $(2,2,2)$ and three with partition $(4,2)$. In the largest block word the product has size 512 and ordinary rank 70. There are seven full lists of 70 and one of 22. In the possible intermediate rank range $7\le j<22$ the smallest value of $8j$ minus the maximum family size is **48**, at $j=7$. Thus the [earlier cut test](campaign56_eighteenpins.md) has ample room for 18 pins here. It cannot by itself make a prescribed last list independent.

Both inequivalent patterns of 18 pins from LVI do extend on this board. On each enlarged alphabet append coefficient zero for the new letter. Use four more distinct words on which the affine reading is divisible by seven and the divided row increases the augmented rank together with the ordinary rows. Each final list has ordinary rank 21 and augmented rank 22. The old dependence still pairs to one with the divided reading. Partition the remaining 490 words by short augmentations among independent sets, checking the size, coverage and full rank again at the end. The first pattern takes 456 direct placements and 34 exchanges. The second takes 457 and 33. The other shapes of sizes 256, 128 and 64 have ranks 50, 34 and 22 and take 19, 5 and 5 exchanges respectively.

The [physical check](fiftyseven/threeread.py) constructs every inverse modulo $7^4$ and corrects it to the full $49I$ with the individual indicators at $7^6$. Level readback checks 432 columns with largest normalized coefficient 3,608. Across all blocks the paid loads in price order are
\[
 433340928,\ 433340928,\ 430821504,\ 375394176,\
 277136640,\ 110854656,\ 88179840,\ 27713664 .
\]
The [certificate](../artifacts/campaign57/threeread.json) retains the words on each label and the correction pivots. These are two physical extensions of the prescriptions. A general theorem on nested optimal *physical* decoders would also have to preserve the assignments of labels across ranks.
