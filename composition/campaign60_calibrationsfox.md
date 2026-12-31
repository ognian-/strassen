# Two changes that do not move the final bill

[Guide](campaign60_calibrations.md) · [Prediction log](sixty/calibrations.md) · [Checks](../test_composition60_calibrationsfox.py)

A new denominator on the Fox panel can leave the guarantee unchanged across a whole interval. On the pole panel a longer private program can lower the cost of a directory while leaving the final price unchanged on **every** clean tree. Both are comparisons of prices after reinstating competitors that were absent in a conditional optimization.

## Exact high-gain law including the first ceiling

[Calculation](sixty/calibrationsgain.py) · [Contacts](../artifacts/campaign60/calibrationsgain.json) · [LIX gain law](campaign59_gainsieve.md)

Retain gains $a,b\ge1$ on 23 and 35 with 23 protected, two losses, all 104 original banks, fallback to the old reading, five free extra positions, deletion of 15 and 26 and no derivative. On the same continuous square let $D,C_3,P,C_5$ denote the first, third, fourth and fifth mandatory magnitudes, $X=|R_{23}|$, $Y=|R_{35}|$. Define
\[
 q_*=\min P/D,\quad M=\max X/P,\quad
 a_*=\frac{q_*}{\inf_{\{C_5<q_* D\}} X/D},\quad
 N(a)=\max\frac{Y}{\min(C_3,\max(P,aX))}.
\]
The optimum fifth-to-top guarantee for **every** $a\ge a_*$ is
\[
 \boxed{\quad \min\bigl\{q_*,\ (aM)^{-1},\ (bN(a))^{-1}\bigr\} .\quad}
\]
Every legal choice of the five other positions attains it. Below $a_*$ no choice can attain $q_*$. Numerically
\[
 q_*\simeq0.0875128873354,\quad a_*\simeq19.8407750771,
 \quad M\simeq0.298805778250,\quad 1/(q_*M)\simeq38.2418589747 .
\]
Thus for $b=1.1$ the ceiling is attained on exactly $[a_*,1/(q_*M)]$. The first possible denominator change at 23 lies strictly **inside** this interval. At larger $a$ the price is exactly $1/(aM)$. The entire plateau on the plane has $a$ in this interval and $1\le b\le1/(q_*N(a))$. Its top edge becomes horizontal near $a=24.5447330746$, after which $b$ can reach $65.6282325677$.

### Check the old leader first

If $D$ stays on top, either five mandatory readings already reach $q_*D$ or the first four and $aX$ do so. At a maximizer of the top relative to the fourth mandatory price, lose 35. All old optional magnitudes are strictly below $q_*D$ there. Thus even allowing the protected reading the fifth is at most $q_*D$, whereas the denominator is at least $D$.

To find the boundary use every top polygon and cut by both signed versions of all eighteen comparisons with $q_*D$. Discard the side once five strict successes occur, and take closures of full cells only. There are exactly four strict successes on every remaining open cell. Cut again by the sign of 23. The linear-fractional minimum is on a vertex. The minimizing value of $X/D$ is about $0.00441075950891$. All ordinary optional readings are strictly below $q_*D$ at this vertex, including position 1. Thus for $a<a_*$ take an arbitrarily close point **inside** its four-success cell and lose 35. No fifth can reach $q_*D$. Using a closed vertex directly in this last step could count extra ties. Exact points and thresholds are stored as integers or rational pairs.

The reverse test protects 35 and lets 23 be lost. The corresponding infimum for $Y/D$ is **zero**. At the witnessing closure vertex all old optional magnitudes are again strictly below the threshold. No finite gain on this protected alternative attains $q_*$. The asymmetry already occurs before paying for the new top.

### Then let the winner change

The [two mandatory upper witnesses](campaign56_foxhold.md#a-corrected-two-branch-law) give $(aM)^{-1}$ and $(bN(a))^{-1}$ against every installation, by taking a bank without 1 and losing 1 if purchased. On the first test also lose 35. On the second retain both. All other ordinary purchases stay below $P$. If $aX$ is actually on top, the four leading mandatory readings give a fifth of at least $P$. If $bY$ is on top then 23 is in service and the fifth is at least the denominator in $N(a)$. These three cases include ties and prove the formula.

Compute the complete $N$ envelope in the variable $z=1/a$ in **both** protection orders. On the [earlier fourth-order mesh](campaign56_foxhold.md#first-event-and-equality-chords) use the signed ordinate $Y_i=R_{35}/P$ and abscissa $X_i=X/P$ at each vertex. Start with $\max Y/C_3$. Include $|Y_i|\min(1,z/X_i)$, reading just the constant for zero abscissa. On every nonvertical edge include both signed interpolations in $z$ between the endpoint abscissae. Indeed after dividing by the positive affine $P$, edge positions interpolate with a common reparametrization. The new cut at $X/P=z$ introduces just these additional vertices. Each side maximizes either $Y/P$ or $zY/X$ on a cell with linear denominator there. Intersect the actual affine pieces on their own domains. The receipt independently compares with direct clipping at positive endpoints and midpoints.

| Protected | First gain of piece | Contact through next change |
|---|---:|---|
|23|1|vertex 27|
|23|8.43501137|edge 27–40|
|23|8.58219387|edge 40–68|
|23|24.54473307|third mandatory bound|
|35|1|vertex 15|
|35|3.44094288|edge 15–59|
|35|7.27794226|third mandatory bound|

The contact numbers denote mesh indices. They are independent of the three [infinite-onset controls on position 15](campaign56_foxhold.md#the-physical-tests) on other sign profiles. The [low-contact target and clipped edge](campaign59_gainsieve.md#the-protected-23-and-erasable-35-service-on-the-entire-gain-quadrant) remain valid. At $a=1.001$ retain the earlier optimal ray. This calculation does not interpolate the whole optimal value for $a<a_*$.


## Refitting the directory on every clean tree

[Calculation](sixty/calibrationsprograms.py) · [Counts, witness programs and frontier](../artifacts/campaign60/calibrationsprograms.json) · [Earlier selected controls](campaign59_gainsieve.md#a-single-program-for-several-visibly-lost-reads)

Retain both original decisions A and C, 38 registers, the same 12,376 lists, every legal clean tree under four reached reads, and each tree's original demand for all repairable lost reads. A lost digit has already been consumed at its particular register. Count each tree once across its tied or shared repairs.

For $P$ branch positions charge $P$ mask bits plus the sum of private word lengths when inline. With a directory of $K$ words, charge $\lceil\log_2(P+1)\rceil+P\lceil\log_2(K+1)\rceil$ and the word lengths once. The complete format includes the clean word and one format bit too.

| Decision | Clean trees | Total visits | Directory improves from private ties | Still improves against inline | Further directory saving by a longer private choice | Still improves against inline |
|---|---:|---:|---:|---:|---:|---:|
| A |16,100|616,298,832|2,775|2,775|4|0|
| C |349,489|13,836,336,101|1,119|1,027|0|0|

For example on the clean A tree
`10011111001010100101010011110001000010010110100`
the three private minima have lengths 38,20,11. Allowing one common 29-bit word at positions 1 and 4 saves two against the best private-tie directory. It costs 80 including the directory counts and pointers. But $69+5=74$ already suffices inline. The extra freedom **does** change a price, and the forecast of a strictly better final price in at least one such case fails. For the [earlier A control](campaign59_gainsieve.md#where-the-improvements-occur), the 13-bit final improvement by choosing ties occurs on 36 trees.

### Rebuild the demand before sharing

Enumerate clean subtrees on pairs of class masks and the exact sorted list of consumed register names. A pure child stops. On a mixed child with one read left, identify every register that separates the two masks. A filter on the first and last set bits discards only registers impossible at their first use. Reinstate already consumed registers before testing the actual digit. For each recursive pair of children form the clean length, visits across all lists, protected visits and **ordered list of repair invocation states**. The parent contributes just the mixed masks before the lost read and the register counts afterward, if any repair exists. Keep multiplicities and the lexically first clean witness. This folds the two populations to 8,300 and 172,045 records respectively. Recomputing the earlier canonical charges recovers every old storage tuple with its multiplicity. Roots have exact private charge 38 on A. On C the root is unrepairable on 11,517 trees and costs 47 on the others.

For a proposed shared block of invocations first try a common separating digit. A singleton uses its privately recomputed optimum. A nonsingleton has at most two further reads in at least one invocation because only one position is a root. Every invocation remains possible before the first common program read. The depth budget stays fixed even if the tight invocation disappears after a branch. A root requiring 38 or 47 bits individually exceeds the entire depth-two budget. The [directory convention](campaign59_gainsieve.md#a-single-program-for-several-visibly-lost-reads) bounds **the whole program** by the least residual deadline in the block. Under this convention a root cannot share with a later invocation. For each remaining candidate enumerate every first digit including constant advances and optimize each shifted successor jointly with at most one remaining read. Test pure successors against the union of demands. Thus the optimizer checks the same word against every invocation in its own coordinates.

Finally enumerate partitions by taking the block of the first remaining invocation. For each attainable block count keep the minimum sum of word prices and a witness. Any real dictionary partitions the invocations according to the word they actually use. Conversely the selected minimizing words supply a dictionary, with any duplicate merged. Restricting each common word length to equal the private minimum of **each** user gives the private-tie control. Actual encoded programs are decoded and applied to every reached list mask on every retained representative, with consumed shifts and both successful and failed visits checked.
