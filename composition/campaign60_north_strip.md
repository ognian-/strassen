# The whole receiver with the cuts concealed

[Question](campaign60_north.md) · [Physical geometry and long strips](campaign60_north_long.md) · [High degrees](campaign60_north_height.md) · [Enumeration](sixty/north_strip.py) · [Evidence](../artifacts/campaign60/north.json)

## The erased address on any number of rings

Use the original sites $0,1,2,3,4$ per ring, in order from radius five. North is absolute index 6, the second site at radius six. At known cuts it is essential at every positive precision exactly when

$$
 c_6\ge2\quad\text{and there exists a later radius }r\text{ with }
 \begin{cases}
 r\equiv 2,3\pmod5\text{ and }c_r\le2,\quad\text{or}\\
 r\equiv 4\pmod5\text{ and }c_r\ge3 .
 \end{cases}
$$

The north node moves from 139 to 187 and its residue changes from four to two. The possible marker residues at a radius congruent to $0,1,2,3,4$ are respectively $(1,1),(0,3),(2,3),(2,1),(0,2)$ in unshifted and shifted order. None is four. Every possible match at two has a unit ordinate and conflicts on the pair alone. Otherwise north occupies a residue with zero targets only and is independently fitted. This extends the [three-ring result](campaign59_renewals.md#a-third-physical-ring-and-the-north-request) and recovers the [four-ring control](campaign60_observations_digits.md). With uniform independent cuts, if there are $s$ later radii of types two or three and $t$ of type four, the exact probability of being essential is
$$
 \frac35\left(1-(2/5)^s(3/5)^t\right).
$$

For the concealed tests below this becomes a sharp change of status on adding the third ring at **every** precision. A pair conflicting at a single legal setting already violates both tests. Singletons always pass.

## Two different tests on all the sites

For a request $S$ let $E$ ask if for every cut vector there exists a polynomial. Let $J$ ask if there exists one polynomial for every cut vector. Both tests read **only the requested-site indicators**, independent fair bits. Cuts are neither sampled nor disclosed. Compare this with the [known-cut and one-step interventions](campaign60_observations_digits.md).

We count all passing requests and minimize the expected number of adaptive indicator reads. We separately minimize worst-case depth. Degree is a different cost, maximized over passing requests after taking the least fitting degree. For $E$ take also the maximum over actual cuts. All indices are zero-based. Each pair in the table gives $E$ first and $J$ second. Mean costs are numerators in units $2^{-20}$, including all unused coordinates by free extension.

| Rings | Precision | Passing requests | Fair mean numerator | First sites | Depth | Worst least degree |
|---:|---|---:|---:|---|---:|---:|
| 1 | 1, 2, 3 | 32 | 0 | stop | 0 | 0, 0, 0 |
| 1 | 4 | 27 / 20 | 2,686,976 / 2,228,224 | 2 | 5 | 2 / 3 |
| 1 | 5 | 27 / 20 | 2,686,976 / 2,228,224 | 2 | 5 | 2 / 3 |
| 2 | 1, 2, 3 | 640 | 1,835,008 | 7 | 3 | 3 / 4, 4 / 6, 5 / 7 |
| 2 | 4 | 470 / 370 | 3,698,688 / 3,330,048 | 7 | 9 | 6 / 8 |
| 2 | 5 | 470 / 370 | 3,698,688 / 3,330,048 | 7 | 9 | 6 / 8 |
| 3 | 1, 2, 3 | 8,704 | 3,112,960 | 7, 12 | 7 | 3 / 4, 5 / 6, 6 / 8 |
| 3 | 4 | 5,394 / 4,668 | 3,960,960 / 3,780,096 | 7, 12 | 14 | 8 / 12 |
| 3 | 5 | 5,394 / 4,600 | 3,960,960 / 3,788,800 | 7, 12 | 14 | 8 / 11 |
| 4 | 1, 2, 3 | 132,641 | 3,666,942 | 12, 17 | 20 | 3 / 4, 5 / 6, 7 / 8 |
| 4 | 4 | 77,531 / 69,729 | 4,086,010 / 3,987,502 | 12, 17 | 20 | 12 / 15 |
| 4 | 5 | 77,271 / 68,949 | 4,093,810 / 3,991,142 | 12, 17 | 20 | 11 / 17 |

For a given length and precision the two tests have the same optimal first sites and the same depth, despite the different answer sets. At precision four the first sites move from 2 to 7 to either 7 or 12 and finally to either 12 or 17. On four rings the fifth digit increases **both** expected costs and drives the worst least degrees in opposite directions, from 12 to 11 and from 15 to 17. Each degree here is a maximum over the requests still passing. A loss can result from removing all previous maximal witnesses.

Two short certificates explain which witnesses disappear. The archive's degree-twelve request 27244 on three rings for $J$ contains mask 2060. The degree-twelve request 911982 on four rings for $E$ contains mask 526350. Both masks fail at the fifth digit, the latter already at cuts $(0,0,2,0)$. For these two masks take the following five nodes and integer weights in corresponding order.

| Mask | Abscissae | Nonzero values, each 125, at | Weights |
|---:|---|---|---|
| 2060 | 101, 106, 141, 146, 246 | 101, 141 | 980, −1305, 1740, −1421, 6 |
| 526350 | 96, 101, 106, 246, 281 | 101 | 8526, −18130, 9657, −111, 58 |

For each row, multiplying weight $i$ by $\prod_{j\ne i}(x_i-x_j)$ gives a constant divisible by 3125. Divide any integer polynomial by $\prod_i(x-x_i)$ and interpolate the remainder. The weighted sum is that constant times the integer coefficient at degree four. But both target sums equal **2500 modulo 3125**. This detects a fifth-digit obstruction from the same weighted finite differences used for [the all-length degree theorem](campaign60_north_drop.md).

Even **one** ring exhibits a change. At four digits the four minimal infeasible masks for $E$ are $15,23,29,30$, and for $J$ they are $5,14,22,28$. Request 5 names a zero and the marker. It fits separately at every cut. With both placements the common polynomial would need to fit zeros 86 and 126 and the value 125 at both 101 and 141. The zeros differ by valuation one, so division by $(x-86)(x-126)$ leaves a linear remainder vanishing at every argument of residue 1 modulo 625. At 101 the product has valuation three, at 141 it has valuation two. The required quotient would be a unit at the former and vanish modulo five at the latter. They are in the same residue. The optimum fair mean falls from $41/16$ to $34/16$ despite the stronger requirement.

The fifth digit can distinguish the deeper obligation even when the fourth already separated the laws. For instance on three rings, $J$ adds minimal masks 2054 and 2060. The archive gives every minimal mask for both tests. On four rings the alternating count of passing requests on the full support is **one** in both tests at all five precisions. Each therefore has full multilinear degree twenty and requires twenty reads in the worst case, even when its expected price changes. These are Boolean degrees. The [integer interpolation degrees](campaign60_north_height.md) have a separate, nonmonotone first appearance.

### What the enumerator certifies

Form every possible node variant, nine per ring. In each residue class enumerate its minimal infeasible variant sets by Newton interpolation. This suffices by the residue projectors. For $J$ project each minimal set to the indices of its required sites. For $E$ keep it only if its variants can be realized together by actual cuts. On each ring a shifted variant imposes $c_r\ge i+1$ and an unshifted one imposes $c_r\le i$. The necessary and sufficient test is nonempty intersection of these intervals on every ring. Minimize the resulting masks again. Every reported obstruction is forced by its actual nodes. Conversely any failing request contains one of these obstructions by choosing a minimal failing subset of variants.

The [Newton test](fiftynine/ringshift.py) orders each next node by the lowest truncated valuation of its product of differences from previous nodes. The corresponding residual must be divisible by the gcd of that product with the modulus. The coefficient is unique modulo the modulus divided by the gcd. Changing its representative cannot affect the remaining evaluations since their products are at least as divisible by five. By induction the resulting coefficients minimize degree too. A nonzero least residue at each new order is forced to be nonzero in every representation, while the constructed representation meets the last such order. The all-zero fit uses degree zero by convention.

The Boolean tests in the table are **stable from precision five onward**. On the full expanded lists all abscissae are distinct. The maximum over a point of the valuation of its product of distances to all other points is $9,11,14,16$ respectively at lengths one through four. If a subset fits one digit beyond this bound, correct its residuals independently by Lagrange interpolation. Each residual is divisible by a higher power of five than the corresponding denominator. Thus the corrected coefficients are integral at five and admit integer representatives at every finite precision. The panel verifies that both minimal obstruction families already coincide at precision five and at this larger bound plus one. Monotonicity then fills the gap. This argument makes no claim that the least degrees stop changing.

For the [price computation](sixty/north_price.cpp) branch at each relevant bit. A zero removes its incident masks. A one removes the bit and drops nonminimal masks. At a constant both costs are zero. Otherwise the optimum is the minimum over first tests of one plus the mean, respectively maximum, of the two optimal continuation costs. Both optimizations use the full decision tree. A relabeling by component and incident mask sizes accelerates repeated values. Memoization retains the entire renamed family, so no inference of equivalence is made from just the sizes. First tests are enumerated again in their original labels.

For the [degree computation](sixty/north_degree.cpp), maximal passing requests suffice by monotonicity on comparable passing sets. Their complements are the minimal hitting sets of the obstruction masks. The program builds these by successively meeting each mask and removing redundant supersets. The two computations retain attaining masks and for $E$ the attaining physical cuts. The separate counting recursion multiplies by the number of free completions each time an input becomes irrelevant. For the alternating sum these free completions cancel in pairs.

## The actual four digit edits

[Joint list study](sixty/north_edit.py) · [LIX controller](campaign59_renewals.md#three-decisions-on-one-four-input-controller) · [Current disclosed settings](campaign60_observations_digits.md)

Use the original four independent switches. Sites $0,1,2,8$ mean entries 785, 809, 852 of list 189 and 916 of list 190 respectively. All other list addresses are disabled. The Boolean table has a one at index $a+2b+4c+8d$ if that request is **infeasible**. First reveal just the individual table. Ask for the common answer over all placements consistent with it. Alternatively, ask for the smallest further message that lets a polynomial realize every individually successful request. The sender knows the placement but never the four switches. The polynomial may depend on the switches and message.

### A constant table gains two terms

Remove the requirement that mask 263 be minimal and take all 25 cut pairs on radii five and six with no external marks. Numbers of list reads are multiples of $1/16$, under uniform corners. The last column prices extra labels once the individual table is known.

| Individual table | Settings | Common table | Lists starting at 189 | Starting at 190 | Residuals after 189 | Extra labels |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 13 | 57504 | 18/16 | 32/16 | 3 | 4 |
| 32768 | 4 | 32768 | 18/16 | 24/16 | 2 | 1 |
| 40960 | 8 | 57472 | 20/16 | 32/16 | 3 | 2 |

On the thirteen settings with no individual failures, the common decision is $ac\lor bcd$. Thus the constant table, formerly requiring no reads, now has an optimal legal strategy. Read list 189. When $a=c=1$ the answer is yes. When $a=0,b=c=1$ the last bit decides. In every other case the answer is no. This takes $18/16$ reads and gives three distinct residual pairs. Correction of the original raw Gray return requires the Boolean XOR monomials at masks $1,3,4,5,8,13,14$. The code derives the correction by finite differences on the old sixteen values and rechecks every corner. The construction changes the answer function while preserving the original four editable addresses.

### The two exterior marks

Reinstate the [current 3,404 settings](campaign60_observations_digits.md). Require mask 263 minimal at four digits and allow one optional external site on each of radii seven and eight. These are independent **external conditions**, outside the two lists. A hidden mark forces the polynomial to satisfy its actual value at every setting in the message. Physically identical node lists are coalesced only after computing the individual tables.

| Individual table | Settings | Distinct node lists | Common table with only this table disclosed | Settings still changed if both mark indices are also known | Extra labels |
|---:|---:|---:|---:|---:|---:|
| 32768 | 2,228 | 59 | 65535 | 120 | 5 |
| 57344 | 796 | 16 | 65535 | 0 | 4 |
| 61440 | 60 | 1 | 61440 | 0 | 1 |
| 61568 | 92 | 8 | 65535 | 0 | 2 |
| 61664 | 20 | 1 | 61664 | 0 | 1 |
| 65534 | 208 | 8 | 65535 | 0 | 2 |

Four of the six old tables now reject even the empty switch request, because the hidden external obligations alone are inconsistent across that table. Knowing the two mark indices removes most of the effect, leaving 120 affected settings.

The last column is exact. For each old table, group settings only if the polynomial on the **whole union of their requested nodes** gives the same answer at every one of the sixteen corners. The [evidence](../artifacts/campaign60/north.json) stores a partition by that test and an equally large clique of pairwise incompatible settings. The partition proves sufficiency without relying on pairwise compatibility. The clique supplies necessity. If the receiver must also learn the table itself from the message, different tables cannot share one. Thus the six individual tables require **fifteen** labels for realizability, a change from three to four fixed-width bits. In the unmarked two-ring experiment the analogous change is from three to seven labels.

These transfers keep the physical edit cost separate from what must be disclosed about the seam. The [radial return](campaign60_north.md#the-reverse-price-of-an-actual-trajectory) likewise finds a difference already when all individual answers coincide. A next test is to withhold only the second mark until after list 189 and minimize the trade between early labels and late residuals, keeping the present complete-polynomial test at each leaf.
