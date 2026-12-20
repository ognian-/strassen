# Campaign XXIV · From common coordinates to reusable programs

20 December 2026 · [Campaign](campaign24.md) · [Experimental choices](twentyfour/protocol.md) · [Tests](../test_composition24.py)

## Transport through two cycles

[Projection algorithm](twentyfour/transport.py) · [Cycle addresses and frames](../artifacts/campaign24/transport.json) · [XXIII originals](../artifacts/campaign23/transport.json)

Start with the exact quotient by the edge and section relations. Losing a dimension of one 18-space rules out any common coordinate projection. If all spaces inject, keep the distinguished section and its reading, and follow the same deterministic greedy row stream as in XXIII. There is a second, local obstruction **after** choosing some rows.

With $j$ independent readings in every space, let $D_i$ be the image of the simultaneous kernel of their restrictions to space $i$. A new reading must kill the common section $a$ and must not vanish identically on any $D_i$. In the original $n$ coordinates the exact number available is
\[
  \sum_{S\subseteq I}(-1)^{|S|}
  2^{n-\dim(\langle a\rangle+\sum_{i\in S}D_i)}.
\]
Repeated ambient descriptions multiply this count uniformly. Its vanishing is intrinsic. Compute it from depth 15, with the original 2,048-trial quota at earlier depths. Every observed restart occurs at depth 17 with count zero. At that depth the residuals are lines, so the equivalent consistency test sends every residual generator to one and $a$ to zero. A restart is necessary **given that prefix**. All injecting cases eventually get a verified inverse.

| Family | Collapsed | Greedy first stream | Requires restart |
|---|---:|---:|---:|
| Original mixed sections | 244 | 386 | 52 |
| Attach a triangle on an edge | 252 | 413 | 63 |
| Attach a triangle at one vertex | 24 | 0 | 0 |

For each old mixed core, adjoin every triangle in the recorded overlap graph sharing exactly one edge with both endpoints, or just a vertex. Deduplicate identical unions and recompute reduced section domains on the combined graph. This gives 45 edge and nine vertex attachments. Empty domains contribute no sections. The distinction between initial collapse and a forbidden last reading survives joining. The table concerns these particular charts. It gives no universal obstruction for two cycles sharing a vertex.

## A second tangent test predicts the next generation

[Calculation](twentyfour/lifts.py) · [Binary counts](../artifacts/campaign24/lifts.json) · [Shared support](twentyfour/paired.py) · [Composite certificates](../artifacts/campaign24/paired.json)

Write $F$ for the five-product parametrization. At a solution $x$ modulo $2^k$, solve the usual linear correction equation and fix one odd input on each of the two scalable factors of each term. The remaining candidates are $x+2^k(h_0+Dv)$. At $k\ge2$ the test for extending **one digit further** is affine in $v$ after reduction in the cokernel of the binary derivative. Indeed all second-order terms have a factor $2^{2k}$ and $2k\ge k+2$. Replacing a sum of bits by XOR changes the next error by a derivative column combination. Compute this affine map at zero and the coordinate vectors, then replay every child against the actual product sum. The previous dual witnesses are controls at the first two exceptional levels.

| Trial 186, moving presentation, zero-based | Free bits | Cokernel image rank | Admissible next parents per successful parent | Counts through modulus 64 |
|---|---:|---:|---:|---|
| 3 | 4 | 2 | 4 | 1,16,64,256,1,024,4,096 |
| 4 | 4 | 2 | 4 | 1,16,64,256,1,024,4,096 |
| 5 | 3 | 1 | 4 | 1,8,32,128,512,2,048 |

At the last computation 256 parents in each presentation produce children. Exactly 1,024 children of each can be extended again. The fixed-support branches stay singletons. Trial 61's four first moving corrections have no child. This is a finite explanation of the observed growth. Extending it indefinitely would require a proof of consistency at every new solution.

For the other tower take the projection $P$ and each 17-column frame $B$ of the 48 paired cuts. Lift the inverse of $A=PB$ from $G=I$ modulo two by $G\leftarrow G(2I-AG)$ modulo $4,16,256$. Check both products and successive reductions. Then keep the **same** $P$, all binary digits and every zero of $B$. Count the minimum number of individual entries of $B$ to change to make $PB$ invertible also modulo 81. A single entry changes the product by rank at most one. For every ternary deficit $d$, the archive supplies exactly $d$ distinct existing ones changed to 257. The determinant and inverse are recomputed by unit pivots modulo 20,736, adding twice another row where necessary. The inverse reduces to the old one modulo 256.

| Chart | Ternary rank 17 | Rank 16 | Rank 15 | Minimum edits across frames | Candidate edits priced |
|---|---:|---:|---:|---:|---:|
| 2 | 120 | 67 | 5 | 77 | 2,425 |
| 9 | 122 | 70 | 0 | 70 | 3,672 |

Exactly 56 of the 96 directly cut endpoint frames work with their literal coefficients at both primes. Across all eight vertices only two of the 48 cuts work literally everywhere. A compatible change of coefficients works on all 48. The result concerns the selected inverse and the support of the frame before multiplying by it. It makes no claim that applying the inverse preserves individual zeros or all integral overlap relations. Compare the [independent endpoint measurements](campaign24_history.md).

## Square paths with paid replacement

[Minimum sets](twentyfour/rotations.cpp) · [All induced trees](twentyfour/rotations.py) · [Cyclic optimizer](twentyfour/turn.cpp) · [Multiplicities and programs](../artifacts/campaign24/rotations.json)

On the sixteen XXIII failures, enumerate the minimum normalized sets again and check every subset intersection. There are 159,600 corner memberships. Enumerate the legal edges between vertices of each set. In these instances the underlying graph is a tree or has exactly one cycle. Try every deletion in the second case, retaining connected trees, and try every admissible clade for each edge. Root at zero. Use a single deterministic topological order per labelled tree. A normalized-value address is the child mask. A reusable physical wire additionally requires the entire signed ancestral path. Its recursive key includes the parent's key, both masks and the clade, which determine both signs.

All corner minima on a square have equal length $k$. For adjacent programs let $d(x,y)$ count the keys required by $y$ and absent in $x$. This is half symmetric difference and obeys the triangle inequality. Between opposite corners 1 and 3 enumerate pairs $(x,y)$ by increasing $d$. Minimize the two routes through corners 0 and 2 independently and add. Stop once twice the opposite distance exceeds the best complete price. Multiply the two tie counts within a pair and sum over optimal pairs. Marginalize those products exactly for each corner. The optimizer stores complete multiplicities and one example. The replayable enumeration supplies the Cartesian factors without expanding every tour.

| Third targets | $k$ | New values per cycle | New ancestral wires per cycle | Optimal value tours each | Optimal physical tours each |
|---|---:|---:|---:|---:|---:|
| 9404, 9436, 16163, 16195, 17596, 17628, 24355, 24387 | 11 | 2 | 10 | 162 | 242 |
| 16180, 16212, 24372, 24404 | 12 | 12 | 24 | 4,320 | 3,429,216 |
| 24761, 24762, 24793, 24794 | 12 | 14 | 24 | 7,776 | 1,026,432 |

The common tree costs $k+1$ at every corner, with no wire changes. A full closed tour visits each corner once and returns the cache to its starting state. On the steady arithmetic-plus-reload bill the common tree pays $4(k+1)$ against $4k+d_{\rm cycle}$. Thus the first eight favor separate trees by two under value reuse, and **every square favors the common tree under ancestral reuse**. Charge the four clade changes equally to both. If the starting cache must also be loaded, add $k$ or $k+1$ respectively and 15 initial clades. The conclusion survives. This comparison optimizes over minimum corner trees and compares the best common tree. Mixed policies using selectively nonminimum corner trees remain to be tested.

## Transition dictionaries

[Address code](twentyfour/targets.py) · [Bijections, inverses and tours](../artifacts/campaign24/targets.json)

The 12-bit address is $70i+j$. Split the sixteen letters by the XOR of the first two normalized targets. In the zero octet choose four of seven, since the last point is pinned. In the other choose four of eight. Each transition acts by two permutations of eight letters and one interchange bit. Encode these as a mixed-radix integer below $2(8!)^2<2^{32}$. Apply the permutations, interchange when indicated, then complement both chosen sets if the new pin is selected. Rank the results in the two original orders.

All 264 tables reduce to **24 different actions**, so a five-bit selector into 24 packed 32-bit entries suffices. That costs 2,088 bits for this collection plus a fixed decoder. Per expanded action two byte tables of lengths 35 and 70 suffice, with two reads, a pin test, up to two complements and two common rank lookups. A literal table costs 29,400 bits, and the 13-bit linear alternative takes 169 column bits with 3,834,600 XORs over the full comparison. Across 646,800 addresses, 161,700 moved words need orientation correction. Every inverse and all 96 round trips of 2,450 messages were checked. The five bits identify a transition. They do not encode the target itself.

## Matched cone pairs

[Angle computation](twentyfour/angles.py) · [Strata and errors](../artifacts/campaign24/angles.json)

Keep the old threshold $97/1000$. Within equal-price comparisons predict forced replacement only for an internal edit with different canonical trees, both edited clades used, and score **at most** the threshold. Force is checked separately by minimizing on the intersection graph. For the holdout exchange leaf labels 5 and 6 inside the second four-leaf component, excluding prior graphs. The old score is defined on every retained comparison. The self-comparison is deliberately degenerate and gives zero norm on every one.

| Internal comparison | Higher score on forced | Lower | Equal |
|---|---:|---:|---:|
| Original matched sizes | 257 | 647 | 332 |
| Also match edited sizes, canonical change and both use counts | 68 | 39 | 197 |
| Fresh matched sizes | 114 | 484 | 180 |
| Fresh with the same extra conditions | 36 | 21 | 46 |
| Unequal branches, matched sizes | 156 | 471 | 695 |
| Unequal branches with the extra conditions | 120 | 112 | 680 |

The reversal depends strongly on mixing edit classes. The frozen rule finds 60 of 87 with 349 false positives on the original edits and 84 of 109 with 266 false positives after the leaf exchange. None of the 37,121 fresh root price ties forces replacement.

The exchange preserves the unlabelled tree shape. As a further test keep the same rule and change the four branch sizes to 4, 4, 3 and 5, using all twelve combinations of shapes in the library. Keep the first twelve target pairs. Check all 2,450 messages on both sides and their intersection for each internal and root edit. No endpoint graph occurs in either earlier set. Among 23,810 tied internal comparisons the rule finds only **16 of 103** forced changes and gives 158 false positives. Again none of the 29,019 tied root comparisons forces replacement. The agreement on the root cases survives the shape change. The internal rule is unsuitable for pruning.

## Circular addressing with every tie

[Streaming engine](twentyfour/boxes.cpp) · [Independent replay](twentyfour/boxes.py) · [Bills](../artifacts/campaign24/boxes.json)

Reset the nine-row ring per compiled corner program. This makes its bill additive over the exact marginal tour counts. The 17,824,528 physical tours give 71,298,112 corner occurrences. The 70,688 supported corner programs yield 66,048 distinct streams, each checked once and reweighted. The initial fifteen rows are clade sums. Remaining rows are signed moves. On replacement remove the outgoing singleton and pair incidences, install the new ones and retain unaffected lists. A pair crossing row eight to row zero requires reversing the sign of the second half of its Walsh coefficients. Independently compute direct sums on arrival. Scan every list, including every tied maximum in logical order. The Python control recomputes all inputs for each Walsh program and a complete example at every square corner.

| Workload | Windows | Full independent butterfly adds | Circular adds | Incidence changes | Wrap sign changes | Maximum ties, counting every coefficient |
|---|---:|---:|---:|---:|---:|---:|
| Tours with multiplicity | 1,354,656,384 | 2,945,162,090,240 | 478,479,151,552 | 432,491,373,696 | 57,038,489,600 | 30,714,779,760 |
| Walsh partner | 67 | 133,628 | 17,762 | 19,368 | 2,880 | 3,250 |
| Updated parent | 71 | 142,580 | 18,834 | 20,686 | 3,264 | 3,309 |
| Two-update attainer | 64 | 131,540 | 17,528 | 19,106 | 2,912 | 3,236 |

The ring holds nine rows of sixteen values, up to 612 requested boxes and at most 1,600 active coefficients, with one preallocated spare pair strip in the C++ layout. Costs exclude off-line compilation, validation and final disposal. No persistent cross-corner box cache is assumed. The Walsh core's gate count and the transformed-box additions measure different operations.
