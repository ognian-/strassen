# XL deductions and checks

[Results](campaign40.md) · [Evidence and reproduction](forty/protocol.md) · [Next questions](campaign41_plan.md)

## Two Pascal sites force the hull price

Consider a single common binary label. Assume the [finite rules used in XXXIX](campaign39_proofs.md#shared-labels-and-curvature). These are zero on singletons, prescribed hyperbolic pair distances, monotonicity, submodularity on intersecting subsets, unchanged price upon adding a site strictly inside a geodesic triangle of sites already present, and half-perimeter $T$ on triples. The last two are additional hypotheses. The experiment with a geometric restriction of a tensor price does not supply them in this space.

In Klein coordinates write
$$
 K(a,b)=\frac{(\sqrt{2a+1},\sqrt{2b+1})}{\sqrt{2(2+a+b)}} .
$$
Take $A,B,C,D$ at $(0,0),(1,0),(1,1),(0,1)$, in cycle order. Write $U=T(ABC)+T(ACD)-d(A,C)=d(A,B)+d(B,C)$. For any sites $G,H$ with $B$ interior to $ACG$ and $D$ interior to $ACH$,
$$
 U-\tfrac12\big[d(C,G)+d(C,H)-d(G,H)\big]
 \ \le\ \delta(ABCD)\ \le\ U .
$$
Indeed, intersect $ABC$ with $ACD$ for the upper bound. Intersect $ABCD$ with $ABCG$, then $ABCDG$ with $ACDH$. The intermediate union cancels. The resulting union contains $AGH$. The two individual prices used are $T(ACG)$ and $T(ACH)$ by interiority. This gives
$T(ABC)+T(ACD)+T(AGH)-T(ACG)-T(ACH)$, which simplifies to the lower bound. If $G,H$ are reflected, the deficit is the excess distance from C to G over half the length of GH.

**Consecutive extensions.** Keep $E=(2,0), F=(0,2)$ and add $(3,0)$ and then $(0,3)$. In the seven-site lower bound use $(3,0),F$ for $G,H$. In the eight-site bound use the new reflected pair. Both endpoints are attained.

| Domain | Lower | Upper | Inequalities per endpoint |
| --- | ---: | ---: | ---: |
| Six sites | 0.8108 approximately | 0.845128242 | [earlier certificate](../artifacts/campaign39/overlap.json) |
| Seven sites | 0.816234672 | 0.845128242 | 1,220 |
| Eight sites | 0.821525875 | 0.845128242 | 3,292 |

The [two new primal and dual pairs](../artifacts/campaign40/geometry.json) use exact rational linear forms in the pair lengths. In [the generator](forty/geometry.py) HiGHS proposes tight equalities and multipliers. Elimination reconstructs every subset variable, reflection identifies equal distances, rational enclosures check every inequality, and the dual has no remaining free coefficient. Indices are bit masks in site order, so 15 means ABCD. Convex interpolation supplies intermediate values. The six-site row uses the same hypotheses.

**A finite equality case.** Use $(13,1),(1,13)$ for $G,H$. Their Klein images are $(3,1)\sqrt{3/32}$ and $(1,3)\sqrt{3/32}$. Thus C is exactly the Euclidean midpoint on the Klein chord and lies on the hyperbolic geodesic. All six strict interior signs for B and D pass [rational determinant tests](../artifacts/campaign40/diameter.json). This pair was found by testing $4(2a+1)(2b+1)=(a+b+4)^2$ for $a>b\ge0$ in order of total. It is the only such pair through total 150. It suffices to add these two directly to ABCD. Every extension to them has
$$
 \boxed{\delta(ABCD)=U\in[0.845128241570,0.845128241572]} .
$$
This excludes the actual Euclidean tetrahedron width, which is strictly smaller by the [alternating affine values argument](campaign39_proofs.md#shared-labels-and-curvature). No numerical evaluation of a dihedral angle is needed. There is no assumption of hull prices on larger subsets in this lower bound.

**Consistency of the subset rules.** A self-contained construction on the entire disk is useful. Integrate the indicator that a line splits the finite set into two nonempty parts. Write the line as $n_\theta\cdot x=t$ and use measure
$$
 \frac{d\theta\,dt}{4(1-t^2)^{3/2}},\qquad 0\le\theta<2\pi,\quad |t|<1 .
$$
Each indicator is monotone. On intersecting sets its submodularity follows by writing it as the sum of the two indicators of hitting a side, minus one. Interiority is automatic. To check a pair, integrate along its straight segment in the disk. In coordinates where $x=(r,0)$ the infinitesimal integral for displacement $(u,v)$ is
$$
 \frac14\int_0^{2\pi}\frac{|u\cos\theta+v\sin\theta|}
 {( (1-r^2)\cos^2\theta+\sin^2\theta)^{3/2}}\,d\theta
 =\sqrt{\frac{u^2}{(1-r^2)^2}+\frac{v^2}{1-r^2}} .
$$
For the equality change angle to the direction of $(\sqrt{1-r^2}\cos\theta,\sin\theta)$ and integrate the absolute cosine. This is precisely the Klein length element obtained by differentiating $(1,x)/\sqrt{1-|x|^2}$ on the unit hyperboloid. A line crossing a convex polygon meets two edges almost everywhere among such lines. The integral is therefore half its perimeter, with a segment counted twice. This attains the forced price and supplies all the overlapping subset prices simultaneously. Existence of a spectral functional on all placed tensors remains open. Circuit identifiers and suffixes in the compiler carry no automatic entitlement to the shared-bit price.

## Which diagonal translates admit an exact reflected chord?

The same conditional price conclusion holds for **every** unit square translated by $(c-1,c-1)$ with $c\ge1$, provided the rules hold consistently on all Pascal sites. A finite reflected chord through $C=(c,c)$ exists exactly when $D=2c+1$ is **not a square**. The square case uses a limit instead. Here $D$ denotes an integer, and the vertex opposite B will be called $B'$.

For a proposed pair $G=(a,b), H=(b,a)$ let $n=a+b$ and $d=a-b>0$. The midpoint condition, after squaring positive quantities, is equivalent to
$$
 (c+1)^2 d^2=D(n-2c)(n+2)
 =D\big[(n+1-c)^2-(c+1)^2\big].
$$
Coprimality of $D$ and $c+1$ gives $t=(n+1-c)/(c+1)$ integral and $d^2=D(t^2-1)$. For square $D$ this would force two integer squares differing by one, hence $d=0$.

For nonsquare $D$ take a positive solution of $u^2-Dv^2=1$ with $v>0$. To see existence directly, the pigeonhole principle applied to fractional parts of multiples of $\sqrt D$ gives infinitely many positive integer pairs $p,q$ with $|p-q\sqrt D|<1/q$. Their nonzero integer norms $p^2-Dq^2$ stay bounded. Choose two of equal norm $m$ and the same two residues modulo $|m|$. Dividing the larger $p+q\sqrt D$ by the smaller gives a unit greater than one with integral coefficients, by multiplying numerator and denominator by the conjugate. Squaring this unit gives
$$
 t=2u^2-1\ge7,\quad w=2uv,\quad
 n=(c+1)t+c-1,\qquad d=Dw .
$$
Here $n,d$ are even and $n>d$ since $\sqrt D<c+1$. The pair $(a,b)=((n+d)/2,(n-d)/2)$ is integral.

**Interiority.** Multiply both Klein coordinates by $\sqrt2$. Write
$$
 A=(S,S),\quad B=(1,r),\quad C=(T,T),\quad G=(T+h,T-h)
$$
where $S^2=(2c-1)/(2c)$, $r^2=(2c-1)/(2c+1)$ and $T^2=D/(2c+2)$. The positive half-width satisfies $h^2=1/(2c+2)-1/(n+2)\ge3/[8(c+1)]$. Now $2S<1+r<2T$. For the first inequality rationalize $1-S$ and $S-r$, and for the second use $(1+r)^2/4\le(1+r^2)/2<T^2$. The remaining strict condition for B inside ACG is
$$
 h>\frac{(1-r)(T-S)}{1+r-2S}
 =\frac{(1+S)(S+r)}{(c+1)(T+S)(S(1+r)+r)} .
$$
For $c\ge2$ the right side is below $1/(c+1)$ because $r<T$ and $r(1+S)>1$. The bound on $h$ suffices. For $c=1$ use the already checked $(13,1)$, corresponding to $t=7$. Reflection proves the other inclusion.

**The limit.** Even for square $D$, take $n$ even tending to infinity and $d$ the nearest even integer to $\sqrt D(n+1-c)/(c+1)$. Then $d/n\to\sqrt D/(c+1)$. The reflected midpoint tends to C and the limiting half-width is $1/\sqrt{2c+2}$, so both strict inclusions hold eventually. If $M$ is the midpoint on the Klein chord, the lower-bound deficit is at most $d_{\rm hyp}(C,M)$ by the triangle inequality and additivity along the chord. This goes to zero. The same number $\delta(ABCB')$ obeys every one of these bounds, so it equals $d_{\rm hyp}(A,B)+d_{\rm hyp}(B,C)$. No continuity of the unknown price is required.

The [translated trials](../artifacts/campaign40/diameter.json) check $1\le c\le50$. There are 46 exact examples. For $c=4,12,24,40$ the code tests totals $10^4,10^6,10^8$. Both C and the midpoint lie on the diagonal, so their radial difference times the maximum derivative of $\operatorname{atanh}$ bounds their distance. All four last deficits are below $5\cdot10^{-8}$. This classifies reflected chords only. A different finite arrangement might still force equality in the four square cases.

## One flagged read for every substitution budget

Keep the [binary rectangle lower model and the unrestricted paired probes](campaign39_proofs.md#a-closed-paired-reader-price). Put
$$
 A=(2e+1)p,\qquad B=(e+1)p+9e,\qquad C=25e+17,\qquad M=\min(A,B,C).
$$
For $e\ge0$ substitutions and one additional flagged erasure, the exact minimax cost is
$$
 \boxed{\max\{M+\min(p,9),\ \min(M+p,C+8)\}} .
$$
For $e\ge1$ this gives in order $(2e+2)p$, $(e+2)p+9e$, $25e+25$, $(e+1)p+9(e+1)$, and $25e+26$. The switches are $9,(16e+25)/(e+2),16,16+1/(e+1)$. [Binary and anonymous games at four errors](../artifacts/campaign40/chiral.json) give the same five pieces.

**Lower bounds.** Spend the flag on the first X or joint request. The no-flag stopping adversary can continue as if this query never happened. It forces $M$ in addition to at least $\min(p,9)$. Alternatively wait for the first joint request, charging $M+p$ if it comes before either single coordinate has reached $e+1$ answers. Before that point return zeros on both singles, as in the no-flag proof. If one coordinate first reaches $e+1$ with no joint request, continue on the two truths differing only in the other coordinate. For $p\ge9$ they force at least $2e+1$ readings of that coordinate in total and a further flag costing at least 8. The cheaper order costs $C+8$. For $p\le9$ the first bound suffices.

**Upper bounds.** For $p\le9$ repeat the paired majority protocol after erasures. For $p\ge9$ repeating the no-flag optimum gives $M+p$ and the single-coordinate protocol gives $C+9$. For the remaining interval start with X at nine, stopping at $e+1$ identical unflagged X readings. If this succeeds before the flag with $i$ X dissents, finish with $2(e-i)+1$ unflagged Y reads at eight and pay at most $C+8-7i$. If the flag strikes X, continue using plain X until there are at least $e$ unflagged X readings in total. From then on use joint requests until one X symbol has occurred $e+1$ times. If there are $i$ X dissents, there have been at most $i+1$ paid pairs. A late flag can leave more than $e$ previous plain reads. For an upper bound charge these excess reads at $p\ge9$ too. At least the final pair agrees with the winning X. Keep its Y and complete a majority with at most $2(e-i)$ further Y readings. The X dissents already consume $i$ substitutions. Total cost in this branch is at most
$$
 9+9e+(i+1)p+16(e-i)=C+8+(i+1)(p-16).
$$
For $p\le16$ this suffices for the plateau. Above 16 it is bounded by $B+9$. Taking the best of the protocols proves the formula, including $e=0$.

## Eliminating a singleton centre from the full restriction

This concerns the [sixteen-slot rational test](campaign38_proofs.md#the-sixteen-slot-test) under the [exceptional-centre hypotheses](campaign39_proofs.md#the-exceptional-wire-centres). It excludes multiplicity one for the paired and circuit projections for **all rational coefficients** under those hypotheses. It leaves the global interval unchanged.

Translate the singleton to zero. A unique coincident slot $c$ would give the transposed singleton by XXXIX. Translate that slot to zero too, absorbing its character signs in $P_x$. The full restriction now reads
$$
 \sum_{x,y}\chi_x(y)P_x\otimes Q_y=I_7\otimes I_8,\qquad
 \sum P_x=I_7,\qquad\sum Q_y=I_8 .
$$
The summands have rank at most one on each side. The four character addresses in the projection must be independent, since otherwise the zero slot would repeat. In the corresponding binary coordinates the shifted observations on $y\ne0$ have zero matrix moments, $\sum_y g_y Q_y=0$ coordinatewise. After a change of basis and absorbing signs, the circuit observations are the fifteen nonzero binary vectors modulo a full-support line $\lambda$. Paired observations are
$$
 g_y=(y_1+r y_2,\ y_3+s y_4),\qquad r,s\notin\{0,-1\}.
$$
Their sum matrix $\sum_{y\ne0}Q_y$ has rank seven.

**Circuit.** By the previous component argument the projected lines of odd multiplicity must span dimension at most two. Two distinct cube vectors project onto the same line exactly when their plane contains $\lambda$. Only 25 such planes meet full support. Their pairwise intersections give 11 possible full-support lines, including the forbidden all-ones line which would introduce another zero. The [exact classification](forty/circuits.py) covers the generic complement, each plane outside further incidences, and the remaining ten lines. For each of these 36 cases the odd representatives together with $\lambda$ span dimension four before projection. Their images span three, a contradiction.

**Paired case.** The two axes each contain three observations and the nine remaining slots give at least one further odd line. Split the matrix-span matroid of the fifteen $Q_y$ into components. For size $N$, sum rank $d$, and matrix span dimension $h$, the previous inequalities are $N\ge2d$ and $h\ge2d-1$. There is precisely one unit of slack in all. In each even component the one-dimensional kernel is generated by the nonzero scalar observations along a single line. The exceptional component must contain the odd directions and hence its kernel is exactly two-dimensional, generated by the two restricted moments.

An even component factors through two complementary subspaces of its $2d$ slots, each of dimension $d$. Indeed its sum has rank $d$ and an invertible diagonal moment annihilates the product, forcing both factor ranks to equal $d$. No value of the moment can occur more than $d$ times, by the complementary-subspace test of XXXVIII. Pair opposite halves of the sorted observations to obtain distinct values in each pair. Enlarge the kernel by allowing a separate scalar moment on each pair. A spanning list is now the two global moment columns and one sparse column per pair. Every entry of every column is known given $r,s$ and the matching.

The missing constraint is on the other factor. Subtract the product of the two sums from the full equation. For each scalar entry of $P$, the vector
$$
 \left(\sum_{x\ne0}(\chi_x(y)-1)P_x\right)_{y\ne0}
$$
belongs to that enlarged kernel. Multiply by $\chi_z(y)$ and sum over all slots, including the zero entry at $y=0$. Character orthogonality returns $16P_z$ for $z\ne0$. Thus if $b_y$ is the row of the spanning list, the fifteen matrices $P_z$ are a common linear image of
$w_z=\sum_{y\ne0}\chi_z(y)b_y$. The sum $I_7-P_0$ has rank at least six. A span of at most five rows, or even a representation of the **sum** of the rows by at most five of them, contradicts this rank.

At least four even pairs are required. Each axis allows at most one, so two disjoint non-axis matches are necessary. In the $3\times3$ grid of values $1,r,1+r$ against $1,s,1+s$, a match of distinct points must change both indices. [Eliminating $s$](forty/ratios.py) in each of 99 disjoint comparisons gives a nonzero polynomial of degree at most two in $r$. The rational roots leave $(1,1)$ or $r,s\in\{-2,-1/2\}$. The first has no four-pair matching. For each of the remaining four choices there are 27 matchings of size at least four. In all 108 cases [sparse elimination](forty/wires.py) exhibits at most five rows spanning the sum. The [records](../artifacts/campaign40/wires.json) retain the matching and the address indices, with independent rank checks in the tests. The proof uses the unprojected equation. Vanishing moments alone would leave these cases alive.

## The least order information in a shared table

The [model](campaign39_proofs.md#a-fixed-machine-with-a-variable-initializer) requires one valid decoder for every cell of a state across **all** visits. The two mandatory letters are 2 and 256. The order can affect only the initial state. For a fixed number of states count the literals in $0,\ldots,511$ whose two initial addresses differ.

* **Unbounded suffix.** Each orientation alone requires 232 states already at free depth three. In [the shared table](../artifacts/campaign40/fold.json) align identical groups, then first-letter images, and align 221 with 252 across orientations. Transfer the column for letter 256 through this permutation. Starting from the two initial arrays, close the pairs (state, literal) under all nine further OR updates after the mandatory prefix. The decoder intersections across this finite closure and both earlier layers are nonempty. This proves correctness for arbitrary suffix lengths. Exactly 18 initial addresses change.
* **A matching bound.** Call a literal private to a group if it occurs only there. Each group has one, and any pair private to distinct groups in the same orientation is separated by a legal prefix. The tests check the separation directly. At the tight count every private member of a group must be sent to its unique state. Aligning the states across the two orientations is a matching. Give each edge the number of literals private to both incident groups. The total edge weight minus the maximum matching weight lower-bounds the number that must change. The [certificate](../artifacts/campaign40/exceptions.json) lists every positive-deficiency block. Exact subset search on each gives total deficiency **18** at 232.
* **Two free letters.** Each orientation has 228 groups with private members and only one potential spare at size 229. Among their private fibres at least two distinct groups contain pairs mapping onto $Q=(391,422)$ after the mandatory letters. At most one group can split, so Q arrives intact. Apply the [core argument](shared_fold.py) to this arrival. The 13 core packets need different hosts. From Q, letter 16 or 64 gives a special packet. For each of these, either it takes a new host or it merges with its unique possible core host and letter 8 then forces a new host. The two resulting obligations are incompatible. The archive checks all four possible special packets with their required next letters. Thus 15 hosts are occupied. In each orientation 214 private groups have at least one member whose current output excludes all 17 candidate core and special packets. These members require the remaining 214 hosts bijectively. Use every such private member in the matching calculation. The deficiency is again 18. Literal 121 is private and separate from these groups in both orders. If assigned one common address it would have to take one of the 15 hosts, yet both first letters must then be supported. The core tests exclude that placement for every candidate. This forces one more difference. The [earlier table](../artifacts/campaign39/fold.json) attains **19**.

These prices count exceptional literals. They do not measure storage bits in an arbitrary encoding of the two arrays.

## Local feasibility and physical execution

**External tests.** The [union search](forty/union.py) redoes the reverse preimage optimization with a split target and selected external destination constraints. A terminal list of zero failed destinations certifies feasibility for every outgoing check at once. In both sets of 16 instances this happens for each of the two viable targets and for the joint choice. The old failures concerned particular packet choices. The search keeps the original size, the split convention and the internal edges. It does not impose all incoming constraints anew.

**Two plus two.** For [dispatch](forty/dispatch.py), a Boolean selection variable replaces each chosen doubleton by two singletons. Impose exactly two choices in each of two arms. Each incoming slot can independently select its destination piece. Both pieces inherit the same outgoing assignments. A match variable on equal labels implies that both pieces exist, and for every letter the selected successors must have a match. Missing pairs give forbidden clauses. A true family of matches is therefore a bisimulation. Conversely the actual quotient gives such a family. Within an arm the active labels are distinct, so a later node earns one unit of saving precisely if it can match at least one earlier node. The total is 1,391 minus these credits. Successive SAT calls across the three arm pairs give minima 1,010, 1,010 and 1,013. Each final lower query is unsatisfiable in this encoding. The archive stores bounds and assignments, without a standalone SAT refutation. Independent quotient replay checks every feasible call.

**Storage.** In the [cut solver](forty/cut.cpp) an ideal of the operation DAG determines the live set. Charge absences at the initial cut and after each operation or output. A required argument returns before the occupancy check. The inherited 17-live lower bound forces every one of the $17-C$ available absences to overlap. A spill can be delayed to the first cut at which it is needed, by retaining its value until then. No absence can close before the last opening. After an operation at most one new value is created. Try every choice for a new absence, and at capacity 15 every subset of remaining absences that fits after a voluntary return. On the final output chain no new values appear. Voluntary returns can therefore leave exactly the excess above capacity after each output. For fixed remaining operations, absent mask and starts spent, a failed duration budget excludes every smaller one. Search integer budgets and replay the winning schedules on all 144 physical programs. All 36 distinct dependency instances give 82 with on-demand returns at 14 and 43 with voluntary returns at 15. The arithmetic program itself is unchanged.

**Chronological reader.** The [first-owner relaxation](campaign39_proofs.md) now has two dummy B positions for the extra negative probes and 383 constraints. The [scaled solution](../artifacts/campaign40/certificate.json) has a primal and a dual at denominator 24. Multiply the objective by 24, subtract the exact weighted rows and bound each negative residual coefficient using the unit upper bound. The lower bound and feasible numerator both equal 377. Thus the fractional gap is $7/24$ to the next integer. The integer bound 16 is attained. In [the reader](../artifacts/campaign40/readers.json) each probe names precisely the previously unvisited owners it hits. Their private positive branches fit depth 82. The plan has two singles, 64 pairs and 16 triples. Separately, moving one cherry member across each of the three rare-answer root splits gives 11,249,064,426,600 admissible trees counted over the three experiments, still with three answer classes apiece.

**Joint child states.** For each of the 18 children choose one complete archived state vector before assessing any of a design's five sites. Charge a base once for that child if some selected position equals the singleton, or in the membership variant contains it. Child 16, numbered from zero, has five or nine choices. All other children have one choice. The [archive](../artifacts/campaign40/sites.json) includes a simultaneous assignment for each distinct price vector, its coordinatewise minima and maxima, and every pairwise difference on the undominated sets. For example, palette singleton costs reduce to $(2,18,16,10)$ and $(17,17,16,10)$. At rates $(a,b,c,d)$ the latter wins for $b>15a$. With membership the first design itself has competing vectors $(2,18,17,11)$ and $(3,18,16,11)$, separated by $a=c$. Selecting coordinatewise minima would incorrectly give $(2,18,16,11)$ for this design.

## Search certificates and their scope

**Walsh signs.** Keep the previously certified minimum number of orders and the [specific order lists](../artifacts/campaign40/walsh.json). Recheck admissibility of every graph at each order, including all 21-live tests. All physical words of a graph must use one order. For sign bit $j$, if $x_j$ of $n$ words have a one, its mismatch price is $x_j$ or $n-x_j$. All first six bits are balanced within every graph. Enumerate the 64 remaining choices per order. For each sign assignment take the minimum charge over admissible orders independently per graph. Summing these arrays grouped by the set of admissible orders uses at most four varying indices on either side, even when adding a second signed copy of one order. [The optimum](../artifacts/campaign40/signs.json) is exact for these lists and for each such duplicate. A different set of orders of minimum cardinality or a new spare permutation could change it.

**Response ratios.** For each of the 264 earlier gain settings and directions, replace $u$ by $(1-x)u+xv\,\sum u/\sum v$ and $w$ by $(1-y)w+yh\,\sum w/\sum h$ in the two products. The partner factors stay fixed. All response differences are affine in $x,y$. Subdivide $[0,1]^2$ at zeros and signed equalities between every two forms. On each cell the fifth-largest absolute response divided by the largest is linear-fractional with fixed signs. The denominator is positive at the vertices and hence throughout the cell. The ratio at a convex combination is an average of the vertex ratios with denominator weights. Thus a minimizing rational vertex suffices. The [integer kernel](forty/square.cpp) checks 13,428,694 line intersections with multiplicity. Relative to the segment $y=0$, 184 minima strictly decrease and none increase. In 133 cases the selected vertex lies strictly inside the square. A [separate four-edge enumeration](../artifacts/campaign40/boundary.json) finds ties on the boundary for nine of these. In the remaining 124 every boundary point has strictly larger ratio. Both scenarios of physical clock variation and the separate five-instrument purchase test use only the stated families.

**Shared suffixes.** In the [transport experiment](forty/links.py), use the same axis assignment and starting doubled masses $(1,3,5)$ as before. After the last edited letter both words have the same counts. For the common remaining word take the hyperbolic distance from these counts to the final counts. An operand-only change costs zero. Round each distance outward to integer multiples of $10^{-24}$, then run shortest paths on lower and upper weights. Also test every single and every unordered pair of additional operation orders by reachability. Both split cases in both move models admit just the common pair $(19,20,26,24),(19,26,20,24)$. Restricting to these purchases attains the unrestricted enclosures. When two internal blocks are frozen, induced connected components can have two sinks under a previously successful priority. The stored witness fixes positions 1 and 3 of a five-letter word, using zero-based positions.

**Finite price labels.** Normalize all gaps on a trace by their common gcd. Among observed roots a single normalized class contains six distinct exact traces and the six scales 1 through 6. The maximum fibre size gives a lower bound of six symbols. The within-class scale index attains it because equal global shape and scale reconstruct every gap. Under separate local normalization, 38 classes contain different exact traces even at identical global gcd. A scale at the root alone then fails. This difference is visible in the [marked coordinates](campaign39_geometry.md) under a unit translation. A baseline ratio $2^g$ becomes $(2^g+1)/2$, whose square differs from $(2^{2g}+1)/2$ for $g>0$.

For a Pascal block of total $s$ and present fraction $p_i$, the next probability after adding letter $i$ is $q_i=(sp_i+1)/(s+1)$. Thus $s=(1-q_i)/(q_i-p_i)$ at any nontrivial positive split. The Gamma recurrence gives the two-step moment ratio $q_i/p_i$. The squared boost lengths independently recover $s$ as $(\sum_i\Vert B_i\Vert^2-k)/(k-1)$ and the angular multiplier is $4/s$. [Exact checks](../artifacts/campaign40/labels.json) cover 524 primitive rays. In particular 32 repeated histories with $p=1/2$ require 32 distinct labels if a decoder must predict the updated fraction or inverse clock. This is a separate domain from the six-symbol trace result.


## Small separating graphs at every larger input bound

For each sign $\sigma=\pm1$ take the odd map $T_\sigma(x)=(3x+\sigma)/2^{v_2(3x+\sigma)}$. Use the [same predecessor convention](thirtythree/rival.py) on both sides. A row is a triple
$$
 x=6n+3,\qquad y=6m+3,\qquad h=T_\sigma^2(x)=T_\sigma(y).
$$
Choose $y=(2^g h-\sigma)/3$ with the unique $1\le g\le6$ making the numerator divisible by nine. The powers of two run through the units modulo nine and $h$ is a unit. The clock values are $a=2+v_2(3x+\sigma)+v_2(3T_\sigma(x)+\sigma)$ and $b=1+g$. Keep $\max(a,b)\le c$ at $c=5,7,9$.

In the bipartite graph for each sign, retain $n\bmod 3^u$ and the bin of $a$ on the left, and $m\bmod 3^v$ and the bin of $b$ on the right. Use the same thresholds for the two signs. With $i,j$ cuts, the price counts the full rectangular alphabet, including unused pairs,
$$
 \left\lceil\log_2(3^{u+v}(i+1)(j+1))\right\rceil .
$$
A witness requires in **each** graph an edge whose component has just two vertices, both present but disconnected in the opposite graph. It can be a different edge in the two directions.

The [enumeration](forty/rival.py) forms every partition by cut positions between observed values. Empty bins can be deleted. At price at most seven the depth sum cannot exceed four. For positive depths the minimum is seven, at $c=7,(u,v)=(1,2)$ with a cut after 4 on each side. The two labels would take eight bits separately. Allow a zero depth and four bits suffice and are minimal, with the same cuts and $(u,v)=(0,1)$. For the latter the negative sign uses $(19665,117987,44245)$ and the positive sign uses $(19671,118029,44261)$. In each graph the join is exact.

**Why a finite lower certificate suffices here.** Let $P=2^7 3^4$ and replace $n$ by $n+P$. The difference in the two inputs is $6P$. For an accepted pair the sum $s$ of both valuations is at most seven, so both valuations are unchanged. The target changes by $54P/2^s$, preserving its class modulo nine. Thus $g$ is unchanged, and $m$ changes by $3P\,2^g/2^s$, a multiple of $3^4$. The same calculation works on reducing an input to its positive representative in the first period. For both signs and every depth pair with sum at most four, the [period log](../artifacts/campaign40/rival.json) groups that period by the two residues and the two **uncut** clocks. Even the largest minimum of $\max(x,y)$ over these signatures is only 93,291. Consequently the original bound $x,y<6\cdot3^9$ and every larger bound already realize all the edges needed for the search. This argument concerns these two word lengths, lift rule, price and clock cutoffs. It gives no stopping-time bound.

**Offset labels.** If the remaining fields at offset $i$ consume $b_i$ bits, an offset prefix of length $\ell_i$ in a total of $B$ has $\ell_i\le B-b_i$. Kraft's inequality therefore requires $\sum_i 2^{b_i}\le 2^B$ and choosing those maximum lengths attains it. The [83 offsets](../artifacts/campaign40/cohorts.json) have mass 1,260,544. A single bucket with a prefix code for the offset needs 21 bits and meets the lower bound. Further grouping cannot improve it since concatenating the bucket and offset prefixes again gives a prefix code. The archived canonical words can equivalently be read as singleton bucket labels.

## Additional finite checks

**Memoized boxes.** In [the reduced search](forty/merge.inc) a key contains the two corners of a box and every remaining linear inequality. Substitute fixed coordinates, delete inequalities whose box maximum is nonpositive, divide by the positive gcd and sort away exact duplicates. The reduced children have the same possible points. Visit once and weight logical counts by the number of occurrences, keeping the actual visit count separately. At 224 the code compares each complete record to the unmerged result, including cuts, unresolved boxes and all counters. At 232 it closes the same six edits with no unresolved box. The two visit totals exclude constructing keys and do not imply elapsed-time speedups.

**Price cuts.** In the [bank search](forty/search.py), force all singleton intersections, then pack disjoint uncovered requirements. Each member needs another distinct paid site. Add that many cheapest available fees to those already committed and one cheapest repair. Prune at equality with the old first coordinate since the question concerns strict savings. If already covered, include all extra sites that could still improve. For each primary bank record the intersections imposing obligations on each uniquely hit site. Group banks only by size, total fee and the full multiset of these repair constraints. With the first depot fixed, enumerate all other depots. The largest of the individual best prices and the second cheapest price at the second depot is the smallest admissible radius. Within this radius pay the two cheapest increments needed to send two distinct failures there. This exhausts the first-coordinate question under these depot rules. Ties removed by the first prune may have different second coordinates.

**Slope perturbations.** For a fixed admissible ratio $r>0$ the minimal next slope is $g+\lceil(g+h)/r\rceil$. Increasing one slope by one therefore increases every subsequent greedy slope by at least one. With $k$ terms and zero-based position $j$ this costs at least $k-j$ in slope sum. The [comparison](../artifacts/campaign40/slopes.json) retains the full extra cost for each position and the actual slack against twice the integral height bound. A reoptimized ratio need not have this marginal cost.

## Connecting the geometric and arithmetic checks

**Marginal cost on a real move.** Use a fresh shared bit at each edge, already present at the site $X$ just after the changed block and also at anchor $R$. Give it an additional copy at the final site $Y$. By the triple rule this costs
$$
 T(RXY)-d(R,X)=\tfrac12\big[d(X,Y)+d(R,Y)-d(R,X)\big].
$$
The value is between zero and $d(X,Y)$. This calculation assumes a new label on each edge. Repeated copies of the same bit along the entire path would require higher subset prices. Use the same anchor throughout a route and test every anchor with doubled masses $(1,3,5)+2(i,j,k)$ for $0\le i,j,k\le2$. Each graph has eleven different nonempty common suffixes. The [path certificates](../artifacts/campaign40/links.json) record 324 strict pair reversals per graph over the 27 anchors. Only the final site itself gives no reversal. At this anchor all charges vanish. With ties resolved by length and path order, the original path is still selected in every trial. This is compatible with the failure of unique sinks when **two internal positions** are fixed. The latter is a different restriction on the vertex set.

**Two checks on harmonic extension.** With 36 available columns choose eight. The constant term can be suppressed by relabelling the two outputs. For zero products all eight linear terms are mandatory. With a single product choose one of 28 edges and any linear terms on its two factors. With two different products, 168 edge pairs meet and 210 are disjoint. Thus the raw count is
$$
 {36\choose 8}(1+28\cdot4+168\cdot8+210\cdot16)=145\,764\,057\,780 .
$$
A 14-clique must lose some edge in each outcome for 13 colours to suffice. A constant value on all observations of a lost edge gives that same value in every odd parity sample on the edge. Hence the filter can retain false positives but cannot discard a successful polynomial. The [full screen](forty/eighth.py) retains 16,012 candidates, tests actual edge masks and returns 15,438 successes on 8,793 supports. Every recorded colouring can be checked directly. The [other direction](forty/harmonics.py) starts with the 116 six-input formulas, adds two linear terms and obtains precisely the same set. The test compares polynomials term by term. The retained-edge classification also distinguishes the eligible parents. Columns 15, 25, 26, 28, 41, 42, 44 and 56 agree in this classification. This finite agreement suggests testing further extensions and does not imply a general deletion rule.

**Fox purchases.** Exclude the three more expensive singleton successes and require the [three necessary coverage constraints](../artifacts/campaign39/fox.json) after two of five additions are lost. For each of 6,909 surviving choices, form all ten trios and all 104 banks. Keep pre-existing instruments only once. Score the smallest fifth-to-first magnitude ratio over the three fixed witness rays, banks and surviving trios. All attain $1/40$ and 234 have neither a negative sign nor two additions in the same plane. Therefore arbitrary nonnegative fees on those two features alone cannot improve upon the selected vector $(0,0)$.

To establish that this feature minimum is feasible we tested additions 1, 3, 5, 15, 19. Group surviving banks by actual width and remove every set of four instruments. The [first pass](../artifacts/campaign40/fox.json) applies the earlier ternary test to 12,434,950 cases. The pencil and exceptional-ray tests resolve 1,449 of 23,752 residuals. The remaining 22,303 entries marked −2 in this first file all have **one-dimensional** kernels. [Exact integer elimination](forty/rays.py) reduces them to [four rays](../artifacts/campaign40/rays.json). The stored projection checks give an obstruction for each pair of planes on each ray. No unresolved case remains for this purchase. The three-ray ranking alone would not have certified any of the purchases.

**Failure of a common dependence.** For the [three learned obstructions](../artifacts/campaign40/variations.json), on columns 7456, 7457, 7459 the two matrices give relations $(-544,217,327)$ and $(-169,122,47)$. The second matrix identifies 7453 with 7456. Stacking the two panels on the four columns gives rank four by rational elimination. The obstructions still reject any bank retaining one of them after a two-row deletion, since failure in either panel suffices. They account for the observed hits through level 33,740, with none in the following 43 levels. This is a finite scan and does not establish periodicity.


**RDIC and the price of splitting.** Keep the tied-action observation convention and the [whole-packet test](campaign31_proofs.md#a-joint-witness-for-tied-rdic-decisions). At a targeted predecessor enumerate all minimum colourings up to identical unordered sets of blocks. Also consider all nonempty bipartitions of any one occupied class, reserving its last group for the original colour to avoid reversal. Permit this extra colour once along a branch and complete the remaining steps by the minimum-duplication choice. The three predecessor layers are the ones in the [record](../artifacts/campaign40/rdic.json). No class encountered exceeded the size-16 enumeration limit. No pending branch remains in either catalogue.

A catalogue fixes all ordinary menus, individual conflicts and singleton demands. At a given address they and the **entire sorted list of incoming groups** determine the conflict graph and first colouring. This permits [reusing the graph](thirtyone/rdic.py) while still branching afresh over colourings. The cache is local to a catalogue and the second branch is also replayed with the boundary and graph caches cleared. A separate run without graph reuse reproduced all 311 local records and the first 320 pooled records exactly. That control stopped at its branch budget. The cached search went on to close the remaining 239. The test reconstructs the full decision tree and checks every child index.

There are 307 paid branches out of 311 locally and 555 out of 559 pooled. Each increases width by one, and even the best paid duplication exceeds the unpaid minimum by one. For the pooled width there is an independent reason. The 44,931 table already meets the sum of per-observation clique bounds. Spending above a local minimum cannot be offset elsewhere at fixed observations. Whether another observation convention or a different upstream partition can reduce duplication is a separate question.
