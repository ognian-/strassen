# A private turn determines the fourth circle

[Prediction](campaign66_product_forecast.md) · [Earlier crossed family](campaign65_tori.md) · [Local constraints](sixtysix/tori.py) · [Counts and controls](../artifacts/campaign66/tori.json)

Take the same binary towers with equal masses and threshold $3/4$. In an optimal four-circle slice retain **only** the graph family
\[
           (x,\,s_z3x+b_z,\,z,\,w_{x,z}),\qquad x,z\in\mathbb Z/8,\quad s_z=\pm1 .
\]
The 64 entries of $w$ are unrestricted initially. Call two neighboring $xy$ graphs matched if each vertex has exactly one vertex on the other within distance one in both coordinates. This is a bijection. It just says no vertex of one graph lies on the other's line shifted by four, the only locus of double coverage. A turn is a triple of equal slopes where the two neighbors are translations of the middle graph by $(a,0)$ and $(0,b)$ in either order with $a,b=\pm1$.

**If every consecutive pair is matched and there is even one turn, then necessarily**
\[
                       w_{x,z}=c\pm3z
\]
**with the same constants for every entry.** No assumption of identity after transporting a vertex round the eight layers is needed. Conversely this answer works even without either hypothesis, by solving $z,w$ first. The proof uses local private requests, then a global constraint on how they can be continued.

## The local reading

Match centers successively. On every resulting path the $w$ values in any consecutive triple must cover the circle. Indeed request the middle center's own $x,y,z$. Each of the three allowed layers supplies exactly its matched vertex. The cyclic gaps of three centers of radius one necessarily have sizes $2,3,3$. In particular successive increments in path order have absolute value two or three with consistent sign. They cannot both have magnitude two.

At the turn normalize the slope to three and reverse the traversal if needed. Index the middle centers by $i=x$ and its matched neighbors by the same label as their middle center. Denote the corresponding triples by $(u_i,v_i,w_i)$. A private perturbation can replace just $u_i$ by $u_{i-3a}$, or just $w_i$ by $w_{i-b}$. To see this put the center at zero. For each of the nine requests $(X,Y)\in\{-1,0,1\}^2$ find the labels $t$ with
\[
        |A+t-X|_8\le1,\qquad |B+3t-Y|_8\le1
\]
at offsets $(A,B)=(a,0),(0,0),(0,b)$. Require a single label in each row. When $a=b$ use $(-a,0),(0,-b)$ and when $a=-b$ use $(-a,-a),(-b,-b)$ respectively. The [four direct tables](../artifacts/campaign66/tori.json) also include the central request.

Renumber by step $-3a$ so the first replacement uses $i+1$ and the last uses $i+k$ with $k=\pm3$. Require all three triples per label to have cyclic gaps $2,3,3$. The exhaustive local result with $v_0=0$ is

| $k$ | Tables | Largest smaller width of the $u$ and $w$ rows | Tables with every increment of magnitude three |
|---:|---:|---:|---:|
|3|13,538|1|2|
|$-3$|13,322|1|2|

Every table has the **same orientation across all eight paths**. Width here is the fewest steps in a circular interval containing all entries of the row. The two tables in the last column each use the same triple on all paths. The normalized central value fixes the translation.

For reproduction the alphabet consists of $8\cdot 3\cdot 2=48$ ordered triples. The two substitutions involve only opposite parities of the index. Assign triples at indices $0,2,4,6$ successively. At each step intersect the allowed sets at the four odd neighbors by testing the directed replacement, reversing source and target for a backward neighbor. The four offsets $1,3,-3,-1$ are distinct. At depth four the remaining domains form an exact product since no odd indices interact. The program expands that product and verifies all orientation, width and equality claims on each table. This computation uses only the three required requests per site. It does not count global winners.

## Returning along a path

Begin at the narrower row of the turn. Traversing eight increments, their magnitudes total $24-r$ with $0\le r\le4$ since two short steps cannot be consecutive. The end value is on the same row, possibly at a different vertex. By consistent orientation all paths therefore move by $-r$ in the same oriented circle. Lift the narrow row to integers in one interval of width at most one. Every movement is now nonpositive since $0\le r\le4$. Their sum is zero because the return is a permutation. Consequently $r=0$ on all paths. The last column of the table gives uniformity at the turn and propagation gives the asserted graph everywhere.

This also gives a test outside the two-family classification. Permit **any fixed slope and arbitrary offsets of alternating parity**, with $w$ still free. Each change of offset is $\pm1$ or $\pm3$, hence matched. When both types occur there is a turn and one line contains 64 entries. If only $\pm1$ occurs, the matched paths have fixed $x$. If only $\pm3$ occurs, they have fixed $y$. In either case after a possible interchange the eight-step argument along each closed path makes the other family a graph at each fixed input. Now the [LXV peak and parity tests](campaign65_tori.md#a-dual-obstruction-when-a-projected-line-saturates) apply. Thus **171–173 are excluded** whenever even one of their compulsory optimal slices has this alternating pattern. The matched-turn theorem also permits changes of slope elsewhere. A line with 64 entries forces at least 176.

This is conditional. Graph layers with an unmatched pair allow a doubled private request, and some matched schedules have no turn. The unrestricted five-circle price remains 171–192. A next test is a return permutation with diagonal steps only, where the orientation comparison must use simultaneous rather than single replacements.

## Going backwards from the 77 trial

In the [two adjacent hidden shifts](campaign65_tori.md#reverse-experiment-with-a-hidden-low-part-alignment) each installed pair serves at most five of the sixteen demands. At 77 at least fifteen slices of 24 would have to be exact. Fix one of the first three counts **before** adding over the sixteen slices. With only one other independent count and the two hidden shifts left, each of the eight independent targets needs at least four entries since $3\cdot5<16$. Each entry contributes to at most three such targets. Thus the price there is at least $\lceil32/3\rceil=11$. One more independent count needs at least $\lceil8\cdot11/3\rceil=30$, and all three need at least $\lceil8\cdot30/3\rceil=80$. The installation with 88 still works. Therefore the exact sixteen-message range extends through 79. The unresolved adjacent-shift interval is **80–88**.

At 80 every cut on a single independent count must have exactly thirty, so inversion forces each installed level to contain ten. At two independent cuts each row and column of the resulting $8\times8$ counts has excess just two above the constant 11. In every exact 11 the remaining independent count has seven cuts of size four and one of five, now by $33-32=1$. At any of the seven, four pairs must jointly cover the sixteen demands. These consistency requirements replace the impossible fifteen exact cuts at 77.

## Holding all physical masks fixed

Use the turn schedule $s_z=1$, $b=(0,3,4,1,0,3,4,1)$, $w=3z$, and independently centers $1,4,7$ on the fifth circle. Keep these 192 prefix sign vectors unchanged. The numerator at count $t$ and prefix $i$ subtracts twice the total mass in the interval between $i$ and $t$ from the full mass. Count all independent tuples receiving a common index with amplitude at least $3/4$.

| Relative weights | Absolute, out of $8^5$ | Positive signed, out of $9^5$ |
|---|---:|---:|
|All equal|32,768|35,433|
|Alternating 1,3|6,144|6,144|

The endpoint eight is a new physical demand in the signed setting. The equality in the last row reflects that at most a single unit of weight can disagree and the last unit has weight three, so none of these fixed masks serves eight. The earlier redesign prices use a different experiment. Here the same positions and masks isolate what the turn construction loses under changed measurements.
