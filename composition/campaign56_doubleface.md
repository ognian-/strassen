# LVI · A fourth missing quadratic leader

[Forecast](fiftysix/changing.md) · [Hypotheses and degree cap](campaign54_lifts.md) · [Three prior exclusions](campaign55_coflags.md) · [Integer record](../artifacts/campaign56/doubleface.json) · [Checker](fiftysix/doubleface.py) and [facets](fiftysix/_doubleface.c) · [Program controls](../test_composition56_doubleface.py)

## Result

Suppose a signed rational triangular program with nine auxiliary coordinates and quadratic definitions and readings realizes the fourteen Jones polynomials identically for fixed $k$. Use the twelve-axis projection of LIV. Under either total-degree priority `udynptsblera` or `yudnptsblera`, the coordinate space modulo affine functions **cannot have a pivot**
$$v=aeu^5y^2.$$
The test uses the given identities. It neither evaluates candidate inputs nor searches for witnesses. The existence of such a program and the other high-degree possibilities remain open. The key new step is to re-expose the same leader with small price changes on the ordinary letters. This makes an inequality strict on the entire neighboring list, while preserving the joint transition obstruction for the three special letters $p,s,t$.

## Initial tests

Use [LIV's scaled volume](campaign54_lifts.md#two-pivots-and-then-nine) with ceiling $2^{21}$, the eight compulsory reading leaders and the 114 cones from [LIII](../artifacts/campaign53/degree.json). Start with all nonlinear monomials through degree nine, the proved maximum. An inserted coordinate word costs one before rescaling, hence uses twice its exponent vector in this hull. Check the original inverse numerators by integer matrix multiplication and sum outer simplex determinants on the horizon of the first insertion to price a second. There are 2,344 possible single words, 74 of degree nine, of which 46 can coexist pairwise with at least eight others each. We deliberately allow the second word to be individually impossible for other reasons.

For each of the 20 degree-nine leaders having 8 through 11 possible neighbors, try every eight-subset. The following two necessary screens suffice to discard 14 of the 20 under either starting order. First, starting with the inputs, repeatedly add any pivot that is a pair leader of the current pool or below its largest repeated pair leader. The first uninstalled pivot in any real program must be among these. Indeed each new echelonized definition is in the span of pair products of earlier coordinates and inputs after affine removal. Linear terms in earlier coordinates can themselves be unwound into such products. A new leading term below the highest products used requires cancellation of a repeated leader. This is a relaxation allowing unused products to be spent repeatedly.

Second, in the final pool count the extra copies beyond one for each repeated product leader. Among the distinct required pivot and reading words absent as product leaders, match the largest missing word to the largest such extra copy, requiring strict domination, and continue. To prove necessity, consider each threshold. Modulo lower terms each distinct product leader at or above the threshold and each missing required leader there supply independent vectors. They must fit into the number of products at or above that threshold. For the chosen $v$, eleven eight-subsets survive both screens in each starting order.

## Moving the exposure

Call either starting order $O$. In order $A$ use weights 1,000 plus the following increments, retaining the lexicographic priority. Letters absent from the table have increment zero.

| Letter | $a$ | $e$ | $d$ | $u$ | $y$ | $r$ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Increment | −6 | −3 | −12 | 2 | 2 | −4 |

All eleven possible neighbors of $v$ have degree at most six and avoid $p,s,t$. Hence $v$ would be the largest term anywhere in the span for $O$. In particular no larger term under $O$ is present. If a larger term displaced $v$ in $A$, the new largest term would have to be a degree-nine word below $v$ in $O$ with eight possible neighbors. Among *all* such candidates in the volume list the largest in $A$ is $aru^5y^2$ of weight 9,004. Thus $v$ remains, with weight 9,005. Retest the two screens in $A$, allowing all neighbors afresh. Eight subsets remain for each priority.

In $B$ raise only $p,s,t$ from 1,000 to 3,000. The eight compulsory reading leaders persist at both ends by inspection, and therefore along the segment. In particular $n$ and $p$ beat $a$ where ties previously mattered. Omitted inputs replaced by linear forms still give lower weight in reading 11. The tests verify the exposed readings and common ordered prefixes on the realized fifteen-coordinate control.

## The first change must be simultaneous

Break ties for the whole segment by adding $\eta^j$ to letter $j$ in priority order, starting at one, with $\eta=2^{1/13}/100$. This preserves the required comparisons through all relevant degrees and makes the twelve perturbations linearly independent over the rationals together with 1. Indeed $x^{13}-2$ is Eisenstein at 2. Interpolate between these perturbed endpoints. All comparisons between ordinary words are unchanged.

At a first pivot change, at least one special-letter word enters, and $v$ must leave because it has no such neighbor. Reduce the old rows on the old pivot minor to an identity. A determinant term of the nonzero new minor matches each old pivot row with a new column, preserving common pivots. Each matched column is no higher than its row's old pivot just before the crossing. Both bases have identical maximal total score at the crossing by greedy elimination. Thus each matched pair has equal score there.

Let $w$ replace $v$. It contains a special letter, since a tie between ordinary words is impossible. The LIV bound through weight ten on **all terms** for ordinary letters of weight one and special letters of weight three applies. A crossing needs weight at least nine. The 130 single-volume candidates at these two weights include all possibilities. If $z$ replaces another pivot $q$ then, in exponent vectors,
$$ z-q=\frac{h(z)}{h(w)}(w-v),\qquad h(x)=\#_{p,s,t}(x).$$
Indeed the two score differences vanish together. Multiply each by the other slope, subtract, and use independence of the perturbations. Common pivots use multiplier zero. Every nonzero move is therefore an integer multiple of the primitive lattice step along $w-v$. Its total degree decreases, so testing the steps down to degree two suffices.

For each $w$ mark every old neighbor $q$ for which either keeping $q$ or making some such move yields a distinct neighbor of $w$ within the volume ceiling. The archive stores these sets as bit masks in the listed order of the eleven neighbors. Only 48 replacements beat $v$ at $B$, and **14** of their masks have at least eight bits. Yet **none** contains any one of the eight old admissible subsets, under either priority. Distinct matches and higher volume tests can only be stricter. This proves persistence through $B$.

## The coefficient obstruction

In $B$ the largest possible other pivot weight is 5,999. Hence after affine removal all eight other echelon rows vanish on the pure $p,s,t$ plane, since every pure nonlinear term has weight at least 6,000. To supply the required pure cubic $-p^2s$ in reading 13, some product of the one remaining high row with a special input must occur. All such products lead at 12,005, above all low-low products (at most 11,998) and the target. Products involving the high row have distinct leaders by cancellation in the monomial semigroup. Taking the largest such excessive product precludes cancellation.

Without the new ordinary-letter prices the analogous persistence test also gives no change, but a low leader of weight 6,000 can still carry a pure quadratic. This is the failed transfer that motivated the second exposure. In the [cubic test](campaign56_crossword.md), normalize a common coefficient basis *before* looking for compatible products. In reverse, the quadratic test shows why a list of compatible endpoints can miss the obstruction from one common intermediate minor. The next test is to optimize the ordinary-letter prices subject to the same finite ordering and collision inequalities on higher-valence leaders.
