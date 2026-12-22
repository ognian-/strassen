# Campaign XXXIV · Proofs and finite certificates

[Results](campaign34.md) · [Metasearch](campaign34_search.md) · [Reproduction](thirtyfour/protocol.md) · [Independent checks](../test_composition34.py)

## A longer delay interval for the one-way reader

Use the [certified-path model](campaign32_proofs.md#delayed-attachment-on-certified-paths) and the [positive operators of XXXIII](campaign33_proofs.md). Start from an odd target and count ordinary time. An admissible inverse letter of exponent $a>0$ costs $a+1$, takes $y$ to $(2^a y-1)/3$ and requires $2^ay\bmod9$ to be 4 or 7. These conditions keep the predecessor integral and prime to 3. Use exactly the same endpoint convention as the earlier merge bound. Nothing here assumes convergence for untested inputs.

For a positive vector on unit residues modulo $r$ define
$$
 K_r W(y)=\sum_{a\text{ admissible}}\lambda^{-a-1}
 W(((2^ay-1)/3)\bmod r),\qquad y\bmod 3r.
$$
The extra trit is needed for division by three. Let $V_0=W$, $V_{i+1}=K_{3^im}V_i$. At block length $b$ require $V_b(y)\le W(y\bmod m)$ for **every** lift. For residual length zero modulo $b$, peeling one whole block and inducting on ordinary time gives an exact-cost count at most $\lambda^d W(y)/\min W$. The empty path satisfies the initial inequality. Dropping terms whose cost exceeds the remaining budget can only decrease a positive sum. For length $i$ modulo $b$, peel $i$ letters first and use $V_i$ in place of $W$. Therefore a merged group at ordinary delay $e$ has size at most
$$
 C\lambda^e,\qquad C=\sum_{i=0}^{b-1}\max V_i/\min W.
$$
The answer rank for $N$ distinct answers is at least $N/(C\lambda^e)$ under the same one-way contract.

The [integer search](thirtyfour/delay.py) uses scale $S=10^{15}$. Round each coefficient through $a=150$ upwards in units of $1/S$. The omitted weight is bounded by $\lambda^{-152}/(1-\lambda^{-1})$. Round that upwards too and multiply by the largest intermediate component, even at residues where many exponents are forbidden. Round the resulting dot product up. The [test](../test_composition34.py) reconstructs the coefficients with rational arithmetic and uses modular doubling on every residue. Only the verified inequalities matter. Failed proposals are inconclusive.

| Precision $m$ | Letters | Certified base | Upper prefactor, rounded up |
|---:|---:|---:|---:|
| 81 | 2 | 1.2664 | 4.595351 |
| 81 | 3 | 1.2658 | 6.840822 |
| 81 | 4 | 1.2658 | 8.205229 |
| 243 | 2 | 1.2658 | 4.225986 |
| 243 | 3 | 1.2650 | 6.745010 |

[Two and three letters](../artifacts/campaign34/delay.json) · [Longer blocks and added precision](../artifacts/campaign34/blocks.json)

**Conditional result.** If $N=\Omega(3^k/k)$ and $L\le12k$, exponential rank persists through $e=\lfloor 7L/18\rfloor$. Indeed $e\le14k/3$ and $12650^{14}<27\cdot10000^{14}$. The modulus-243 two-letter bound is preferable at short delays. The three-letter bound at 1.2650 is preferable asymptotically. Neither the density hypothesis nor a restriction on general algorithms follows from these counts.

### Simultaneous joins and their cost

For either sign $s$, let $u=T_s^2(x)$ for $x=6j+3$. Its unique least positive one-step leaf partner is $y=(2^a u-s)/3$, choosing $a\in[1,6]$ with $2^a u\equiv s\pmod9$. The other choices increase $a$ by multiples of six. Hence maximizing the individual minimum height gives the minimum height for **all these joins simultaneously**, with no exclusivity between partners. The same argument applies to the maximum of the two ordinary lengths. There is also a uniform height bound. Since $u\le(9x+5)/4$, $y\le48x+27$ and $x<6\cdot3^t$, three additional trits suffice for every $t\ge1$. The [table](../artifacts/campaign34/rival.json) attains three for both signs starting at $t=3$.

At height 11 and cost at most nine, keeping the partner in the original height and charging six low trits of **each** address gives 6,534 ordered cell pairs per sign with only 90 in common. This distinguishes projected relations. A relation between individual labels requires the additional premise that the labels are constant on the observed cells. Neither the reads nor the unrestricted global joins justify that premise.

## What an adaptive reader must learn

**Eighty clade questions.** The [named packing](../artifacts/campaign34/readers.json) fixes the same 77 internal clades below 18 children for both modes of d6 box 125. Split a permutation into two combs and join their roots. Each legal tree adds 17 clades including the same cut. The reader asks whether a specified clade is present. For each of two answer families, the variable sets in the record are pairwise disjoint *within* the family. The 82 trees with minimizers $\{1,2,3,4\}$ and 80 trees with $\{3,4\}$ therefore survive a common adversary. Answer shared clades truthfully, all other requests negatively. Each query eliminates at most one tree per family. After 79 queries the transcript still permits both answers. This applies to adaptive exact recovery, including zero-error readers with a worst-case cap. A single winner can be shared. No matching upper bound is claimed.

The [physical construction](thirtyfour/readers.py) recomputes 18 prices per retained sample using pinned states and continuation masks. It checks all required and prohibited clades. The public test checks 94 distinct laminar internal clades per tree, winners and disjointness. Sampling selects certificates. Their validity does not require representativeness.

**Chiral optimum 51.** Use the [XXXII bad first replies](campaign32_proofs.md#chiral-optimum-42) and the [XXXIII upper strategy](campaign33_proofs.md). Suppose the budget were 50. If the first question costs nine, erase it. The substitution problem still costs 42. For each of the 34 cheap first questions use its recorded bad first reply. If the next question costs nine, erase that question. After removing the erased step the resulting policy would handle precisely this first transcript at total cost at most 41 including the first question. The per-reply exclusion in XXXII already rules this out, including candidates that lied on the first reply. If the second question is cheap, the [explicit pair](../artifacts/campaign34/optics.json) can answer both questions together and honestly. Erase the next expensive question. The pair agrees on every cheap question and still needs three distinguishing questions in the worst case under a substitution. Two can be answered to agree with one candidate and then the other. Four expensive questions cost 36 against the remaining 34. This exhausts the first two decisions. Repeating the 42 strategy through the flagged erasure costs at most 51.

**One reliable paid bit.** Fix case 204, the first public fibre of probe zero and the canonical private first policy. A leaf has a clean set, a spent set and elapsed time. On unioning leaves, keep the maximum elapsed time for each physical label and remaining fault count. A common continuation must work at that time, which also suffices at all smaller times. Each query decrements the budget and carries a candidate with one fewer fault exactly when it disagrees. A common goal stops the search. If some possible trajectory has no remaining time, no new query is legal. Feasibility is hereditary on leaves. Thus the [partition recursion](thirtyfour/packing.py) can reject any infeasible partial colour class and exchange the names of the two colours at the root. The [34-leaf record](../artifacts/campaign34/packing.json) excludes total prices 10 and 11 and attains 12. The test replays each saved branch including every remaining substitution. This is a fixed first policy and transcript. It does not lower-bound other private first trees.

## Signed compilation and topology

For a fixed signed program, let $R$ be the set of operations still to run. The live labels are all terminal outputs and all inputs needed by $R$, minus the labels yet to be produced. A new operation is ready when both its arguments have been produced and the barrier permits it. The cap applies after the argument retirements. [Direct breadth-first enumeration](thirtyfour/compiler.py) at 16 uses no scheduling preference. Each of the four distinct certificates has layers of sizes 1, 19, 12 and 4 and eleven dead states, including earlier stops. Every ready edge at a stop exceeds the cap. The test reconstructs every edge from operands and outputs. All 144 programs have a signed peak-17 completion. This proves their exact peak under the displayed barrier.

The dated solver takes a cumulative union of ancestors of all products due by a given time. All remaining ancestors must fit the remaining slots. Equality forces the next operation into the union. Cache this set by date. A ready operation that retires at least one argument can be moved to the front of an **undated** suffix without raising the intermediate peak, since the argument retired there has no other remaining use. The dated solver only uses that reduction after discharging the deadlines.

The [Walsh calculation](thirtyfour/walsh.py) releases 25 in addition to the prior pairs. Removing 25 can restore two inputs at once. For each mixed graph propagate sets of date triples at each remaining set. Encode each triple as an index in base 12 with zero denoting undated. Marking a distinct result at position $p$ shifts the set by $12^i p$. The fixed later suffix has a common boundary live set checked backwards. Union the surviving triples, preserving a signed representative for every new subset. Comparing componentwise upper closures tests every deadline, including incomparable triples. Two-way inclusion holds even though the exact timestamp sets change.

On the second [Walsh corner](../artifacts/campaign34/links.json) the cut itself is affordable. Operations 17 and 19 each overflow and 23 alone fits. Recursive continuation still fails. Allowing one more slot succeeds. Making one current live label free throughout is a diagnostic relaxation that retains the label and its dependencies. The first corner already exceeds 21. The analogous compiler obstruction uses the same remaining-set test, with different physical labels.

Each recorded six-position window has all 240 linear extensions of its induced dependencies, each with a common signed suffix. Orient adjacent incomparable exchanges toward a fixed linear extension. Inversion count decreases and every nonminimal word has an adjacent inversion. Disjoint reductions commute across one of the 288 squares. Overlapping reductions involve three descending letters, necessarily pairwise incomparable since the current and target orders both respect the poset. They meet across a complete braid hexagon. Induction on inversion count identifies all descending paths relative to their endpoints. Reversing edges then contracts every loop using squares and hexagons. The complex is simply connected. Its finite diameter excludes an isometrically embedded line. The four universal-cover controls remain separate.

## Quantitative geometry

**Adjacent triples.** Keep first-coordinate spacing two and integer backup coefficients of magnitude at most $M$. Write successive backup differences as $d,e$. Equal differences make recovery singular. For independent errors of absolute size at most one on the two readings, choosing the middle point as reference gives inverse row sums $(2+|e|)/(2|d-e|)$ and $(2+|d|)/(2|d-e|)$. Taking an endpoint as reference also forces $(4+|d+e|)/(2|d-e|)$. Thus the maximum of these three quantities is a necessary bound at every adjacent triple. For $D=\max(|d|,|e|)\le 2M$ the first two alone give at least $1/4+1/(4M)$. This universal bound is weak. It leaves the global integer optimization open.

The [numerical search](thirtyfour/pascal.py) grows asymmetric convex sequences from a flat central edge using adjacent tests, with both signs of the backup allowed. Binary search proposes increments. Acceptance recomputes **all** triples, each omitted coordinate and all four error corners at magnitude 0.01. The objective is absolute change in the integrated area at masses $(1/2,1/2)$ on that finite error set. The analytic primitive avoids quadrature for area. No claim concerns interior noise extrema. The 3D loop instead uses quadrature for the hyperbolic connection. Its reversal and 256 versus 512 subdivisions give numerical checks, without a rigorous truncation estimate. On the common round projection the loops fix the base normal and act by rotations of the same tangent plane, which commute.

**Signed bank failure.** The [positive factors](../artifacts/campaign34/fox.json) satisfy $w-u=d e_1$, $y=r w-L$, $z=r u-L$ with $L=d(e_1+e_2+e_3)$. Therefore the difference of products of linear forms is $d^2 X_1(X_1+X_2+X_3)$. It is nonzero and the four factors are entrywise positive. The same difference has support at most four after every one of the 40 remaining measurement maps. Split the support into two sets of at most two and use one product on each part. The received vector lies in both error balls.

The new clock direction is the signed half-difference of axes given by the first negative support pair with distinct residues modulo three in the first mixed bank. This is a choice of control. On reversing a coefficient use the opposite interval endpoint. Each witness envelope is a maximum of affine functions, bounded above on the tetrahedron by its largest vertex value. Taking the minimum of those upper bounds and comparing with the best achieved vertex gives equality for both interval conventions. This proves the continuous statement for that simplex. The amplitude test at ratios $1/2,1,2$ remains finite.
