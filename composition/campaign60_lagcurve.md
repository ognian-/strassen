# The same pentagon determines a code and a Jones purchase

[Question and forecasts](sixty/lag.md) · [Two deadlines](campaign60_lagwarning.md) · [All budgets](sixty/lagcurve.py) · [Six reports](sixty/lagfive.py) · [Walsh replay](sixty/lagwalsh.py) · [Price bounds](../artifacts/campaign60/lagcurve.json) · [Minimal edge sets](../artifacts/campaign60/lagfive.json) · [Actual addresses](../artifacts/campaign60/lagwalsh.json)

**The three-name case is the only one where a damaged hint can beat clean names with the same zero-error capacity, across the two signed Jones lists and every finite one-call channel.** Six possible report symbols are necessary to realize the advantage. At that size the contact pattern is forced up to two missing edges. The [LIX four-bit addresses](campaign59_pentagon.md#from-walsh-addresses-to-two-pentagons) give this channel directly, and its optimal two-use code in turn recovers their incidence up to a change of basis.

## One announcement at any length

Use exactly the [signed warning contract](campaign60_lagwarning.md). Each first failure has its own worst cost over all reports. Count a unit of saving for guaranteeing a purchase of at most five and a second unit for at most four. The baseline is $72\cdot6=432$.

Allow any finite channel without feedback. An input may return any member of its specified nonempty set of reports. The sender chooses one input. Let $m$ be the largest number of inputs with pairwise disjoint report sets. They can transmit $m$ names with zero error. A block of simultaneous channel uses counts as one channel under the same definition. The clean savings $S(m)$ are the [previously installed values](campaign60_upgrade.md#more-purchase-options-and-more-warning-bits).

| List | $S(1),S(2),\ldots$ through saturation |
|---|---|
|FIRST|0, 35, 50, 61, 70, 76, 81, 85, 89, 92, 95, 97, 99, 101, 103, 104, 105, 106, 107|
|ADVANCED|0, 40, 56, 66, 73, 79, 83, 87, 90, 93, 96, 98, 100, 101, 102, 103, 104, 105|

For every channel the saving is $S(m)$, **except possibly FIRST at $m=3$**, where it lies between 50 and 53 inclusive. Both endpoints occur. In particular with $f$ substitutions and $e$ erasures in $n$ binary symbols the exact bill for every $n$ is

$$
432-S\big(A_2(n,2f+e+1)\big),
$$

where $A_2(n,D)$ denotes maximum binary code size at minimum distance $D$, including the single-word option. Indeed the report sets are disjoint precisely at distance at least $D$. Three such binary words always extend to four by adjoining their bitwise sum modulo two. This formula leaves determination of general binary code sizes to that separate problem.

### Why the upper bounds apply to every physical decoder

Represent each possible unit of saving by its set of qualifying menus, as in [the two-date proof](campaign60_lagwarning.md#convert-the-integer-requirement-to-a-finite-test). A family of guaranteed savings with pairwise disjoint supports, together with the first loss requiring all six, gives distinct inputs with disjoint report sets. Thus at most $h=m-1$ guaranteed demands can have pairwise disjoint supports.

The following verification is exact. The [archive](../artifacts/campaign60/lagcurve.json) stores the bins as masks of demands, the feasible lists of singleton menu names, and all final clique bounds. The singletons are demands with just one qualifying purchase. Let $I$ be the subset of their menu names forced by the guarantees. There are 18 possible names on FIRST and 16 on ADVANCED. Check all $262144$ and $65536$ subsets respectively.

1. For a fixed $I$, credit all demands whose support meets $I$ at once. Of those left, ignore empty and singleton supports. Put $q=h-|I|$. If $q<0$ this case is impossible. At $q=0$ no remaining demand can contribute.
2. Place the demands of support size at least two in disjoint families. Process them by increasing size, then by the list of menu numbers, moving each number in place by a common shift modulo 63. Put a demand into the first bin disjoint from all its predecessors there. After removing the demands meeting $I$, credit at most $q$ from each bin. The test tries shifts zero through eight and 16. One successful upper bound suffices.
3. Exactly eight cases on FIRST and seven on ADVANCED need one more test. All have $q=1$. The remaining guaranteed demands must have pairwise intersecting supports. Take the largest intersection of the remaining list with a maximal compatible family.

These counts use only the incidence of legal physical purchases. Construction at the clean price uses the actual menu lists, rechecking their union of guaranteed savings at both cost levels. At $m=3$ the next experiment supplies the extra upper target of 53 on FIRST and attains it.

## Exactly which six-symbol channels can improve the bill?

On FIRST, hold $m=3$. At most five report symbols give exactly the clean 50. At **six** report symbols an improvement requires one reserved symbol available alone as an input. On the other five form the graph of exact two-symbol inputs. Up to relabeling, the following are all possibilities with a gain.

| Pair graph | Guaranteed saving | Bill |
|---|---:|---:|
| Complete or missing one edge |53|379|
| Missing exactly two disjoint edges |51|381|

An input is specified by its allowed set of reports. The pair graph need not be the whole list of inputs. Under the hypothesis $m=3$ other inputs cannot change these two prices.

**Necessity.** The forced first loss needs at least one report selecting all six spares. Every useful input can return only cheap reports selecting feasible four- or five-reading menus. If it can force a single report, all guaranteed savings that use that report are covered by its menu. The remaining guaranteed demands have pairwise intersecting supports. Otherwise those two inputs, the single report and the forced full-price client would give four independent names. The maximum over one menu together with one intersecting family is 50. The same bound applies if all reports of one useful input select the same menu.

Consequently any improvement requires useful inputs selecting at least two different cheap replies. Even if all pairs of those replies were offered, a demand would need coverage by two of their menus. Pad to five by repeating a menu if necessary. Of the $\binom{25}{5}=53130$ nondecreasing assignments of five useful menus **only one** gives more than 50 by double coverage. In order it is

$$
31,47,55,59,62.
$$

All five are distinct and each deletes one of the six spares. Thus six report symbols are necessary. At equality the full-price client has just one possible report. Among the five others the $53$ covered failures all save one each.

**Which edges are necessary?** Removing pair $(31,59)$ costs zero. Removing $(47,55)$ costs two. Each other individual removal costs at least three. These are counts of customers with exactly the indicated two qualifying replies, so no larger input can replace a required pair. The [enumeration](sixty/lagfive.py) also checks every subset of the ten edges. As the two removable edges are disjoint, any three of the five symbols already contain an available pair in either winning graph. Thus any larger useful offer can be replaced by a pair. This proves necessity and sufficiency, and rules out 52 at this alphabet size. Two clean symbols plus an independent third one have the same $m$ yet save only 50.

## Recovering the Walsh labels from the two-use optimum

Take a reserved singleton and a graph of two-element offers on five further report symbols. Allow two simultaneous uses. The largest possible number of reliably distinguishable inputs is **ten**. There is one singleton by singleton, at most two products of singleton and pair in each order, and at most five disjoint pair by pair rectangles. For the last bound, each of the five rows can contain at most two disjoint pairs, hence ten row occurrences serve at most five rectangles.

Equality for rectangles forces every row to occur twice. The five first-coordinate pairs therefore form a loopless degree-two multigraph. If it contains a doubled edge the remaining three vertices must make a triangle, whose edges would need three disjoint second pairs. This is impossible on five labels. Thus the first projection is a cycle. The same proof applies to the second. In particular, two possibly different graphs attain the full five rectangles exactly when both contain a spanning cycle.

Write $E_i=\{i,i+1\}$ modulo five along each cycle and put the five rectangles in first-cycle order. If the second pairs are $E_{\pi(i)}$, adjacent first edges must have disjoint second edges. Thus $\pi(i+1)-\pi(i)=\pm2$. Changing sign would repeat an edge. This forces

$$
\pi(i)=b+2i \quad\text{or}\quad b-2i.
$$

Either rule works. The checker finds ten schedules on a fixed pair of cycles and 1,440 choices of five disjoint rectangles when both projections are unrestricted. A single common index in both places permits only two disjoint rectangles when the cycles are identified pointwise.

**Reverse to arithmetic addresses.** Suppose each second offer is specified by a binary row $r_i$ on five four-bit columns $s_j$ using $r_i\cdot s_j=1$. The optimal schedule, after a cyclic change of names and orientation, gives the matrix $C_{ij}=[j-2i\in\{0,1\}]$. Its kernel consists of constants, since each adjacent sum must vanish. It has rank four over the binary field. In a factorization $C=RS$ through four coordinates both factors have rank four. Every four rows and every four columns are independent as the only dependencies are the complete sums. Two such realizations differ by a single change of basis and its inverse on the other side, since the columns of $R$ in either realization are bases of the same image. This recovers the binary placement up to exactly that equivalence.

The [historic lists](campaign59_pentagon.md#from-walsh-addresses-to-two-pentagons) are
$R=(9,5,11,1,6)$ and $S=(8,7,9,4,2)$. In row address names the five paired inputs $(r_{3i},r_i)$ are

$$
 (9,9),\ (1,5),\ (5,11),\ (6,1),\ (11,6).
$$

A row returns either column on which its binary dot product is one. The [replay](../artifacts/campaign60/lagwalsh.json) reads the actual LIX table and verifies the pairs and their disjoint products. This gives a necessity statement for the incidence behind the pentagon. The schedule supplies no scalar weights, tensor rank conclusion or descent over the rationals.

## Purchasing sums of addresses

Allow the zero address to give the separate full-price symbol. Nonzero addresses map bijectively to the fifteen nonempty even subsets of the five columns. The vertices $r_i$ give the cycle edges. The five adjacent sums $r_i+r_{i+1}$ give four-element offers, each already containing a cycle edge. The five diagonal sums $r_i+r_{i+2}$ give the remaining pairs. Here addition is binary. For one use on FIRST, the optimal savings over *all* assignments of replies are as follows.

| Additional diagonal sums | Number of lists | Saving |
|---:|---:|---:|
|0, 1 or 2|16|50|
|3, with the two missing pairs incident|5|50|
|3, with the two missing pairs disjoint|5|51|
|4 or 5|6|53|

For example, adding addresses $2,4,8$ permits assigning the five columns, in order, to masks $31,62,47,59,55$ for a saving of 51. The [control](sixty/lagwalsh.py) prices every subset using all $5!$ assignments of the sole improving multiset and the clean alternative. Requiring the originally indexed vertex actions alone gives a useful negative control. Their five-cycle is sufficient for the two-use optimum and insufficient for any single-use gain.

With two simultaneous uses **all** these lists have $m=10$ and the same bills, 340 on FIRST and 339 on ADVANCED. With three uses at least thirty names are available, exhausting both savings curves. Thus the first decision is sensitive to extra incidences that the second decision can safely forget. A next test is to constrain a second use to a physically compatible continuation of the first, and see exactly when the doubling schedule stops being legal.
