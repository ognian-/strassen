# Common repairs, retained paths and future decisions

20 December 2026 · [Campaign XXV](campaign25.md) · [Protocol](twentyfive/protocol.md)

## A common position at all 115 stalls

[Algorithm](twentyfive/transport.py) · [All 1,840 deletion counts and examples](../artifacts/campaign25/transport.json)

Reconstruct the original greedy prefixes, including the anchor and all sixteen selected readings. The old outside count at rank seventeen is zero for each of the 52 original and 63 joined restarts. Keep the anchor. Delete one selected reading and ask for an ordered pair of new ones. Each remaining local kernel has dimension two. For a basis $u,v$ in quotient coordinates the two rows $x,y$ must satisfy
$$
 y\cdot((x\cdot u)v+(x\cdot v)u)=1
$$
over the binary field. This determinant condition is necessary and sufficient on that plane.

Restrict both readings to the span of all these planes and the anchor, of dimension $d$ between 5 and 14. They vanish on the anchor. Set the first plane's restriction to the identity, enumerate the $2^{d-3}$ possible first rows, and solve the displayed linear system including the fixed second-row coordinates. A consistent system of rank $r$ contributes $2^{d-r}$. Multiply by six for the ordered bases on the first plane and by $2^{2(n-d)}$ for the arbitrary extensions to the ambient $n$ coordinates. Counts refer to actual row words, so extensions agreeing on the tested space are counted separately.

Exactly **1,675** deletions permit repair. In every positive case we invert the completed matrices, transport the frames and check the prescribed identifications on every edge. The intersection of the 115 deletion masks is 12,320. Positions **6, 13 and 14**, numbered from one after the anchor, each work everywhere. Deleting any one of these, then taking the first solvable pair in the stated enumeration, gives a single rule. The two replacement words depend on the instance. One changed reading is minimal because all unchanged prefixes stall.

## Why the fourfold branches persist

[Normal form](twentyfive/lifts.py) · [Integer base points, kernels, duals and counts](../artifacts/campaign25/lifts.json)

For trial 186, under the same normalized first-odd-entry convention as XXIV, the only surviving presentations have indices 3, 4 and 5, starting at zero. Each has a signed integral solution obtained by replacing residue 63 in its recorded modulus-64 witness by $-1$. The program checks the entire integer tensor. With fixed zero entries the normalized derivative kernel is zero in all three cases, so the exact solution continues uniquely. All five other presentations have a first-step dual. For trial 61 the unique moving presentation with children modulo four has four such children, each with a verified dual modulo eight. Its other moving presentations and all three fixed presentations already fail the first step.

With zeros movable, write $d=4,4,3$ for the respective dimensions of the normalized binary derivative kernel. **At modulus $2^s$ for $s\ge2$ the complete number is $4^{s-1}2^{d-2}$, of which exactly $4^{s-1}$ lift one more step. All of these lift indefinitely.**

Here is a proof. Two terms in each integral solution have the same middle vector. With their first and last factors grouped into two-column matrices $A,C$, replace them by $AM,CM^{-t}$, where
$$
 M=\begin{pmatrix}1&u\\v&1\end{pmatrix},
 \qquad u,v\equiv0\pmod2 .
$$
Renormalize the first columns' prescribed odd pivots by units and put the scalings back on the last factors. This preserves $AC^t$. The first factors are independent modulo two, so $A$ has a unit minor. The two normalized lines determine $u,v$ uniquely by taking the coordinate ratios in that basis. At level $s$ this gives $4^{s-1}$ distinct exact family points with four distinct family children apiece.

At level two enumerate every normalized derivative correction. The four with zero next syndrome are precisely the family. For the induction, take an exact family point $z$ lifting a viable parent at level $s-1$. All level-$s$ children are $z+2^{s-1}h$ with $h$ in the fixed normalized binary kernel. For $s\ge3$ mixed Taylor terms vanish modulo $2^{s+1}$. A child extends exactly when
$$
 (J(z)h)/2\bmod 2\ \in\ \mathrm{im}(J\bmod2),
$$
with normalized coordinates understood. Scaling directions contribute zero, so the full derivative image gives the same test. Changing the representative of $h$ by twice a vector changes this class by an image element. Only $z\bmod4$ matters, and the four family residues modulo four already occur among the parents checked at level three. Each has exactly four successful corrections. The four known family children exhaust them. This proves the claimed induction. The executable additionally enumerates every child, rejects duplicates, checks every coefficient and independently compares viable sets with the family through modulus 64.

## How many positions can be shared across eight vertices?

[Search and obstruction check](twentyfive/paired.py) · [All 48 menus](../artifacts/campaign25/paired.json)

A position $(j,i)$ adds $+256$ or $-256$ to a present coefficient in column $j$, using the same sign at every vertex. The strict menu requires presence at all eight vertices. A second menu applies the same instruction wherever present, leaving literal zeros unchanged. Both signs exhaust the two nonzero ternary changes while preserving all binary data modulo 256. The objective counts distinct instructions within a cut. The old 147 counts individually changed entries across 384 frames.

| Rule | Zero | One | Two | Three | Impossible |
|---|---:|---:|---:|---:|---:|
| Present everywhere | 2 | 7 | 25 | 2 | 12 |
| Apply where present | 2 | 30 | 16 | 0 | 0 |

For a column subset $S$ take its original projected columns at one vertex and every allowed correction vector on $S$. If their ternary span has dimension below $|S|$, invertibility is impossible even with arbitrary coefficients. This gives a certificate for every blocked cut. Else enumerate by increasing number of positions starting from the largest local rank deficit. Prune only if a remaining rank deficit exceeds the number of available moves, including a skipped vertex at a tight step. Repeating an address can always be combined modulo three. Thus the reported finite successes are optimal. Every success has a two-sided inverse modulo $256\cdot81$ reducing to the XXIV binary inverse, hence also consistent at all dividing precisions.

The second menu uses **62 instructions**, touching 348 physical entries in the first optimal witnesses. Eleven cuts require one more instruction than the largest local deficit. The independent physical-entry optimum remains 147. Counting common instructions can favor spending more physical edits.

## Edit sequences and nonlinear target messages

[Action chains](twentyfive/targets.py) · [Dictionary, transitions and stabilizers](../artifacts/campaign25/targets.json)

Recheck the 264 literal tables, 24 distinct actions and 96 closed paths of XXIV, including every inverse at every one of the 2,450 messages. Add reverse edges to the measured root and mirror moves. The 264 ordered source pairs each see four reachable pairs. Every path from a specified source to one destination induces the same permutation, verified on every closing edge. Over these components the pending product takes **51** distinct values. The 150 distinct triples of old action, edit and resulting action agree on all messages.

For a machine that must later answer an arbitrary message query and is promised composable external edits, 51 states suffice. Distinct actions differ on a message, so all are required if the source is hidden. Six bits store that state. A public source permits a local table of at most four states. This accounts for a pending action separately from a target message (12 bits), transition routing or the old 2,088-bit dictionary with its per-table selectors.

If arbitrary dictionary symbols can follow one another the result changes. A point-stabilizer chain on the 16 positions gives orbit lengths $16,7,6,5,4,3,2,8,7,6,5,4,3,2$. Each step takes orbit representatives, forms the stabilizer generators by returning to the base point, and strips already represented images by inverse multiplication. The product is $2(8!)^2$, the whole group permuting two octets internally and exchanging them. Its action on pairs of four-subsets modulo simultaneous complement is faithful. An exchange cannot fix all messages with one component held fixed. Without exchange, fixing every message requires a uniform choice of identity or complement on both families, by varying one subset independently. Complement cannot be induced by a point permutation since all subsets containing one point have common intersection there and their complements have empty intersection. Fixing every four-subset fixes every point. Thus unrestricted sequences need 32 state bits.

## Retaining unused wires through a square

[Tour solver](twentyfive/rotations.py) · [All menus and tied minimizers](../artifacts/campaign25/rotations.json)

Keep the complete XXIV independent optimum counts as controls. For a second, explicitly finite menu take all fifteen XXIII subset witnesses and the four paths of one indexed XXIV ancestral optimum per square. Deduplicate identical ordered operations, then admit a program at every corner whose graph contains its labels. Compile the signed paths again. This gives 96 lists across sixteen squares, including concrete common trees one addition above each corner minimum. The new extrema are exact **within these menus**. Optimizing over every nonminimum tree is open.

Each corner requires $k$ or $k+1$ wires. Reuse by normalized output or by complete labelled ancestry. Charge arithmetic above $4k$ plus one or two per load. Compare empty arrival and periodic service. With no retention the next load count is the size of the next set difference. With capacity $k+1$ or $k+2$, retaining one item across a gap saves one load and takes one spare slot at each intermediate corner. Group gaps by the mask of those corners and maximize saved loads by integer recursion on the four capacities. For a periodic tour include the gap back to the next period. For cold service charge each first use and omit the wrap. Loads are at corner boundaries. This model allows any already computed, labelled value to remain live.

At unit load price with full ancestry every square chooses the common path. Overhead is four periodic or $k+5$ cold at either cap, compared with old minimum-size-only periodic reloads of 10 or 24. With normalized reuse and periodic service, no retention costs four in this menu. At cap $k+1$ four cases fall to two. At $k+2$ four reach zero, eight cost two and four cost four. The cold totals above the first $k$ loads at this last cap are 2, 4 and 5 with multiplicities 4, 8 and 4.

## A circular register over all physical visits

[Driver](twentyfive/boxes.py) · [Signed coefficient loop](twentyfive/boxes.cpp) · [Totals](../artifacts/campaign25/boxes.json)

Across **17,824,528** tied XXIV physical tours, concatenate all four corners from a cold start. A nine-row window crossing a boundary needs at most eight rows of the next program. Those are always fixed clade additions. Therefore the exact path multiplicities at each corner suffice, without assuming independent choices at successive corners. Shift each initial physical slot by the cumulative stream length. At a warm arrival the last sign row and its pair with the first clade leave, costing 192 coefficient removals. The next eight rows are already installed. Check one whole traversal per square against this split, the reset aggregates against XXIV and the signed maximum against direct sums.

| Counter | Four resets | Continuous |
|---|---:|---:|
| Windows | 1,354,656,384 | 1,782,445,056 |
| Ring additions | 478,479,151,552 | 492,168,389,056 |
| Incidence updates | 432,491,373,696 | 531,738,345,600 |
| Reversed boxes | 30,800,784,384 | 46,200,378,944 |
| Maximum ties, with multiplicity | 30,714,779,760 | 32,461,220,506 |

The 24 extra windows per tour raise total work while lowering work per window. For the seven distinct signed circuits every one of the nine initial slot offsets has the same maximum occupied coefficient count, **1,600**. This is the minimum over those circuits with their actual orders. The physical wrap changes signs on half the pair coefficients and the correction preserves every maximum and tied winner. Other topological orders are outside this comparison.

## The shape transfer fails

[Experiment](twentyfive/angles.py) · [Predictions and misses](../artifacts/campaign25/angles.json)

Replay the earlier leaf exchange and 4,4,3,5 panels, including their common optima. In 3,3,5,5 use all nine pairs of five-leaf shapes, editing either triple or moving the root. Reprice the shared clade intersection so a different chosen path alone never implies a forced change. At equal price the frozen local rule requires changed canonical paths, use of each edited clade and score at most $97/1000$.

| Edit | Equal-price forced | Detected | False positives | Missed |
|---|---:|---:|---:|---:|
| Root | 0 | 0 | 0 | 0 |
| First triple | 92 | 13 | 85 | 79 |
| Second triple | 76 | 22 | 71 | 54 |

Within matched marginal sizes the concordant, discordant and tied comparisons change from $(1050,216,443)$ to $(467,1092,180)$ on moving the edited triple. Even the preferred direction of the score reverses. The separate raw high-score test stores all failed addresses. Neither score supports pruning.
