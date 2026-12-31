# LX · A directory chosen by two announcements

[Plan](sixty/instruments.md) · [Calculation](sixty/instruments_books.py) · [Books, masks and paid choices](../artifacts/campaign60/instruments_books.json) · [Earlier smallest failures](campaign58_preview.md#sharp-minimal-conflicts-on-the-disjoint-columns)

## All pairs of different groups

Use exactly the 123 pairs of words with disjoint short columns from [the historical directory](campaign56_turnbooks.md#one-choice-for-two-records). One word from each of two different groups arrives, in order. A common old optimal book must serve both at 14 bits each. The 1,098,845 old bits stay fixed. Word 0 remains neutral at 17 bits and may pad a shorter request. Control the two prefix body prices at equal marker lengths in the challenger and service, with installation charged separately in numbers of distinct old books. Choosing a short column for one group never restricts a different group, by the original load calculation. Each book can be described for this purpose by 123 bits choosing the supported polarity. If neither is served on a group, filling that slot with either choice can only help.

| Available information | Minimum distinct books | Protocol |
|---|---:|---|
|Both words before the common choice|10|One four-bit name|
|First word only for an early name, then one final bit|185|246 early alternatives, then one bit|
|Fresh choice at each record|2|One bit twice|

The middle protocol **buffers the first record**. The first announcement must be determined without knowing the second word, and the final bit is received before either record is read from the chosen common book. It does not assume that a prefix already emitted with one book can silently be reinterpreted under another. Under an immediate binding choice knowing only the first word, any other group admits an adversarial opposite second demand. No number of extra installed books solves that stricter common-choice game. Renewal eliminates the obstruction by reusing the two constant books.

### Ten with both words known

Treat the installed books as rows, with each group's allowed polarity recorded in its column. All four ordered bit pairs have to occur on every two columns. Nine rows cannot suffice. Complement columns as needed so each set of ones has size at most four. The sets are pairwise intersecting and incomparable. Raise all smallest sets one level at a time to distinct immediate supersets until all have size four. This preserves incomparability because an unraised larger set could not contain an original smaller set. At level $i<4$ each family of sets has at least $(9-i)/(i+1)$ times its cardinality in upper neighbours by counting incidences, so a simultaneous assignment exists. In a cyclic ordering of nine points at most four of its length-four arcs can belong to an intersecting family. Indeed the graph of disjoint arcs is a nine-cycle, with start differences $\pm4$. Average over all orders to bound the family by $4\binom94/9=56$. Fewer rows could be padded to nine.

On ten rows take any 123 of the 126 size-five subsets containing the first row. Every two overlap and have both directed differences, and their union misses a row. This is the archived construction.

### One bit still to come

For a fixed first group $i$ and polarity $b$, the two possible final books both have to allow that polarity and must be opposite on **every other** group. Otherwise some second demand fails. Thus their difference over binary vectors is
\[
          d_i={\bf1}+e_i.
\]
No such pair can serve a different first request. All $246$ distinct alternatives are necessary and the later bit then suffices. Charge eight early bits at fixed width and one more late. The question is how many **distinct installed books** can implement those alternatives.

Here is a general result for odd $n\ge5$ groups. The exact minimum is $2+3(n-1)/2$. For $n=123$ this gives 185. The proof uses the shape of the equality case of a cube edge count.

*Set $m=n-1$.* The first $m$ directions are independent, with $d_n=\sum_{i\le m}d_i$. Complete them to a binary basis. Each of the $m$ coordinate directions must have at least two edges in the chosen set of vertices, to serve the opposite first demands. The remaining basis coordinate only distinguishes the two cosets.

Compress each coordinate by moving any single occupied point of its two-point fibre to the zero position, leaving doubles unchanged. This preserves edges in that direction and cannot decrease edges in any other direction, since the intersection of two neighbouring fibres is only enlarged in cardinality. The compressions yield a down-set. Two edges in each required direction force the empty set, every one of the $m$ singletons and some pair containing each coordinate. Thus at least $1+m+m/2$ books are needed. At equality the pairs form a perfect matching, with no other vertices or unused coordinate. All required directions have exactly two edges, so no compression ever increased any of their counts.

**Why equality fails for the last direction.** In the compressed set the required-coordinate edges form $m/2$ squares joined at the empty vertex. Reversing any step preserves a connected union of these squares, with disjoint coordinate pairs, attached in a tree at single vertices. To see it, a square not using the reversed direction has all its vertices in a fixed layer. Its four occupied base fibres include at most one double fibre. Indeed the two double fibres are the opposite parallel edges in the unique square using that direction, and a different square shares at most one vertex with it. The single fibres on the remaining path must move together, since opposite singleton choices at adjacent fibres would have increased an edge count in the forward compression. The square thus survives, attached to one endpoint of the same double fibre if present. The square using the direction has both layers intact. Connections among projected neighbours persist, because no overlap was gained in compression. Reversing the spare coordinate moves the connected set to a common layer for the same reason. Equivalently, the connected union still has all $m/2$ edge-disjoint squares and exactly $1+3m/2$ vertices, forcing the tree attachment property.

In such a tree of at least two squares, two vertices differing in **all** $m$ directions must traverse every square and cross it between opposite corners. They exist only when the squares lie on one path and each inner pair of articulation points is opposite. In that case the endpoints are uniquely determined in the two end squares. There is at most one edge in direction $d_n$, which cannot serve both polarities. For $n=3$ a single square has two diagonal pairs, explaining the small exception.

For attainment start at zero and link squares in directions $(d_1,d_2),(d_3,d_4),\ldots$ through opposite corners. Each square offers both polarities for both directions, since the other generator flips that bit. The final corner is $d_n$, giving the first edge in that direction. Add the single vertex $d_1+d_n$, creating the other edge from $d_1$ with opposite last polarity. The archive maps every actual first word to its two book indices. Independent sender markers, the earlier 245/491/737 minimal cycle obstructions and this full-alphabet installation answer different questions.

## Returning the deadline to real schedules

### A persistent Pascal length pair

Use the [LIX byte grid](campaign59_sharedlengths.md) on 12 files, 52 candidate widths and all 1,326 ordered-by-size pairs, retaining the pinned shear contract, rank placement and public totals. Send one bit before the final choice and possibly another. At either stopping time the message must select one common short/long setting on every file it can represent. Only the **message** persists. If the second bit is used the earlier setting may be replaced before installation.

| Information at the first bit | Best bytes after one | Best after two retaining that one-bit bill | Best after two without that requirement |
|---|---:|---:|---:|
|Order only|633,544|633,216|633,216|
|Mode only|634,200|633,372|633,372|
|Full file identity|633,544|633,216|633,172|

For each possible group $S$ compute $G(S)$ by adding the file bills before optimizing the common pair. For a first bit with groups $S,T$ the early price is $G(S)+G(T)$. After full disclosure let $F(S)=\min_{U\subseteq S}(G(U)+G(S\setminus U))$. The late price is $F(S)+F(T)$. Exhaust the first partitions up to interchanging groups, minimizing these two bills in each priority order. The optimal first bit separates order 65, with the other orders together. The **44-byte** refinement penalty is real even on the full-identity experiment. A late-first design costing 633,172 after two bits needs at least 633,832 at the first. These prices exclude any communication surcharge and do not claim new rank reconstruction costs.

### The same demand on charged pages

For the [nine existing pages, 1,368 reserved bits and 17,986 queries](campaign59_coldpages.md) send a comparison of the unknown real fee with a threshold, then a second comparison on the chosen interval. A book here is a supplemental layout. At either deadline select the layout after learning the capacity. Keep the originally priced construction and hit costs $g+hp$. Require the first bit to achieve its one-bit optimum over $0\le p\le9$.

| Capacity in bits | One-bit worst excess | Permitted threshold | Best with both bits |
|---|---:|---:|---:|
|1,424|12|6|0|
|1,488|107/3|221/57|17/2|
|Unknown until decoding|45|$[257/69,4]$|13|

Here all three **unconstrained** four-name prices survive. At tolerance $r$, each layout's regret set is an interval. Starting at the left endpoint extend to the farthest covered point at each capacity and take the smaller one. This gives the maximum reach after one message. Reflect fees for the other end. The possible early thresholds are exactly the overlap. At the second deadline extend twice from each end at the proposed later tolerance. Intersect both reaches and the first threshold interval. This is necessary and sufficient for an ordered two-level code. The verifier uses rational comparisons, retaining the exact original capacity-specific physical offers. The unrestricted previous four-entry lower bounds certify optimality.

### A paid comparison against a repeat

Keep the [three repeat ledgers](campaign59_coldpages.md#reverse-test-on-a-paid-latch), with one acquisition error, the ordinary and lost-first-hint trials, and independent comparison and explicit-symbol fees $x,y\in[0,1]$. A common early bit may depend on the order, before either fee and either hint condition. The receiver then learns the fees and condition, and chooses the four-test latch or no latch. Number the three orders 0,1,2. The best common grouping separates 0 and merges 1,2. Its worst total excess above three order-specific decisions is **$3795/32$** in each hint condition, versus $6457/16$ or $3223/8$ with no information and zero when both bits are available. Silence carries no free marker.

Indeed, with signed advantages $a_i,a_j$ from the original ledger, a merged pair costs $(a_i)_++(a_j)_+-(a_i+a_j)_+$. On either side of $a_i+a_j=0$ it is convex. Testing the four corners and the line contacts with the square gives worst losses of $11583/32$, $1947/8$, $3795/32$ in pair order without the lost hint, and $23133/64$, $15543/64$, $3795/32$ with it. One group must contain a pair, and the same minimizing pair works in both trials.

The [index and orientation law](campaign60_instruments_prefix.md) measures the deadline on a damaged message. Here even a clean message can lose value because the setting selected later must refine the earlier partition. Next charge the delay itself by demanding that already emitted prefix bits survive every later choice of book.
