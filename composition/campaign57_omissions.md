# Correcting and extending the first even exception test

[Earlier proof](campaign56_switchdegree.md) · [Registered lengths](fiftyseven/switches.md) · [Full class lifting](fiftyseven/omissions.py) · [Evaluator](fiftyseven/_omissions.cpp) · [Surviving classes and direct checks](../artifacts/campaign57/omissions.json)

**Correction.** The LVI data at depth 20 contain 744, which the text overlooked when naming 14,312 as the first positive survivor. The original 192 residues and their count are unchanged. Reinstating 744 matters to the proof. A direct calculation on the actual 744 weights gives the first nonzero omission at **21**. At 14,312 the first one is 23. Thus the original final conclusion about lengths below 14,312 is recovered with the additional check.

For consecutive marks, the test concerns the multilinear degree on bits of the fractional report, in both directions. At even $k\ge6$ a surviving length has no witness yet for degree $k-2$. One nonzero $G_b$ at $b\le k-2$ proves that degree by the [one-omission criterion](campaign56_switchdegree.md#an-exact-test-at-every-even-length). We replayed the actual weights at all even lengths 6–28 and checked the following exact class counts.

| Last tested $b$ | Even survivors modulo $2^b$ | First positive |
|---:|---:|---:|
|20|192|744|
|21|176|14,312|
|22|184|14,312|
|23|208|127,718|
|24|256|127,718|
|25|284|127,720|
|26|296|127,720|
|27|268|127,720|

### Removing two redundant lift bits

In the LVI unit-root parametrization $z$ is the sum of the $b$ lower contributions, weighted by $2^i$ times odd numbers $w_i$ all one modulo four. The reported parity is the XOR of bit $b+1$ of $z$ over all lower assignments. For $b\ge3$, changing $k$ by $2^{b-2}$ multiplies every contribution by $\alpha^{2^{b-2}}\equiv1+2^b u\bmod 2^{b+2}$, since $\alpha\equiv1\bmod4$. Thus the difference in the measured bit is
\[
           \operatorname{bit}_1(uz)\ \oplus\
           \operatorname{bit}_0(uz)\operatorname{bit}_b(z).
\]
The first term cancels since the low two bits occur equally often. For the other, restrict to $x_0=1$, the only possible contributing case. Write $z=w_0+2s$. The parity of bit $b-1$ of $s$ is zero by the full lower-monomial calculation at $w_1\equiv1\bmod4$. Adding $\lfloor w_0/2\rfloor$ leaves it zero since the lower $b-1$ bits of $s$ are a permutation and this increment is even. This proves period dividing $2^{b-2}$. The driver compares all uncompressed scores through 17 and restores all the old classes at 20.

A block split at twelve summands evaluates the parity without storing an exponential vector at the full precision. It sums the low and high partial values before multiplying by the common scale. Unsigned arithmetic is used only when the required bit fits. The direct cases use the unreplaced recurrence $u_0=2,u_1=1,u_{j+1}=u_j-4u_{j-1}$, with no unit-root substitution. The class calculation through 27 already proves degree $k-2$ both ways for every even $12\le k<127720$.


## A square-root-sized carry calculation

[First long columns](fiftyseven/firsteven.py) · [Literal data](../artifacts/campaign57/firsteven.json) · [Block sweep](fiftyseven/halfcarry.py) · [Integer evaluator](fiftyseven/_halves.cpp) · [Extended data](../artifacts/campaign57/halfcarry.json) · [Independent tests](../test_composition57_switches.py)

The direct scan on the first cases failing to separate at 27 reaches the first omission 32 at 4,322,022. Length 4,322,024 still passes 34. To reach higher, split the $b$ inputs at $a=\lceil b/2\rceil$. For the common scale $g$ a pair of contributions is $gu+2^a gv$. For $b\ge2$ the individual bits at $b+1$ cancel on taking parity over the other half. The only possible change is a carry at the boundary. Put $D=2^{b+1-a}$. The pair contributes just
\[
           [\ (\lfloor gu/2^a\rfloor\bmod D)+(gv\bmod D)\ \ge D\ ] .
\]
The lower discarded digits cannot contribute a carry from the second summand. Accumulate $gv\bmod D$ in a parity histogram, suffix-sum that histogram, and use one lookup per low sum. This takes $O(2^{b/2})$ word operations and space per scale. The implementations use unsigned wraparound only above the bits needed and one direct comparison at $b=1$. The independent checks include even and zero scales and arbitrary shifted terms.

The fast evaluator reproduces **every class list** of the original scan through 27, including its nonzero and zero classes, and the individual tests through 34. Every intermediate list now stores just the residues at that depth. A first cross-check caught an in-place list extension when preparing the next depth. The corrected runs agree entry by entry.

| Last tested $b$ | Even survivors modulo $2^b$ | First positive |
|---:|---:|---:|
|29|276|2,478,824|
|32|360|4,322,024|
|36|428|345,699,048|
|37|436|532,804,328|
|40|436|532,804,328|
|41|412|6,400,418,822|

At that point take the first twenty positive survivors in order and switch back to actual trace weights from powers of the integral companion matrix modulo $2^{b+2}$. The latest first successful test among those twenty is at $b=50$, for $k=122,788,377,320$. All twenty fail to be exceptions. The twenty-first residue is **129,437,987,560**, below $2^{41}$. No other positive lift can intervene before it. This proves both ordinary degrees equal $k-2$ at every even length from 12 to **129,437,987,558**, inclusive. The next untested length is not asserted to be exceptional. These are bit degrees of the specified ordinary chart. No lower bound for a different coding is inferred.
