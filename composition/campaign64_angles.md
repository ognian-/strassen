# Three norms can disagree when every pair fits

[Earlier shared zero](campaign63_sharedangle.md) · [Prediction](campaign64_forecasts.md) · [Exact program](sixtyfour/angles.py) · [Extremal rays](../artifacts/campaign64/angles.json)

Keep the two Gaussian weights $1/4,5/8$, with their remaining mass on the hexagonal rays, one rotation per subject, and movement up to $\epsilon$ on **each** sample of each subject. Compare on the projective circle. The decision is whether their observed laws could be identical. Rotation must be common across the named norms, whereas each measure coupling is freely optimized.

| Norms | Least $\epsilon$ in degrees, rounded | Cyclic shifts on 96 units |
|---|---:|---|
| 13, 37 | 11.45566846 | 6, 9 |
| 73 | 11.18462989 | 9 |
| 241 | 10.46766081 | 9 |
| 613 | 9.60267949 | 42 |
| 73, 241 | 11.18462989 | 9, 9 |
| 73, 613 | 11.18462989 | 90, 90 |
| 241, 613 | 10.89579113 | 87, 90 |
| 73, 241, 613 | **11.37426809** | 90, 87, 90 |

At $\epsilon=\pi/16$ each pair fits and the triple fails. One common origin can therefore carry a **ternary** distinction absent from every two-norm decision. Disclosing a separate origin for even one norm destroys it. This reverses the result at 13 and 37. The first row recovers the earlier threshold independently.

## Why the list exhausts all couplings

At each prime form the four Gaussian rays from $a^2+c^2=p$ and the six hexagonal rays from $b^2+3d^2=p$ by reflections and rotations. All representatives have squared length $16p$ after scaling. Split weight $w/8$ into $3w$ equal units on each Gaussian ray and $2(8-w)$ on each hexagonal ray. A common observed law gives a coupling with separation at most $2\epsilon$ by conditioning on each received point. Conversely take midpoints. By integral matching on clones one permutation suffices, since any fractional solution implies the neighbourhood inequalities by counting.

For fixed rotation take the feasible matching of least sum of squared circular distances and extend by nearest lifts to the real line with period $\pi$. Strict crossings can be uncrossed. Two distinct origins in order whose destinations are reversed can exchange those destinations on every translate, preserving the bound and strictly reducing squared cost. No translate of the same matched point can cross itself. Equal clones may be ordered consistently, or perturb the positions by arbitrarily little with corresponding slack, then take a constant subsequence of permutations. The resulting order-preserving bijection of lifted lists must be a shift. Here $2\epsilon<\pi/2$ throughout.

For shift $k$ take differences of sorted lifted angles $y_{i+k}-x_i$, advancing the destination list by $\pi$ on wrapping. Their extreme values give a closed interval. Each norm may shift this interval by an integer multiple of $\pi$. Find the shortest segment containing one such interval per norm. Its midpoint gives the rotation and its length is **$4\epsilon$**.

Normalize the left end to $[0,\pi)$. It can be taken from a left endpoint. For each tested start move each candidate up to its earliest lift starting there or later. Choose the smallest right endpoint independently per norm, then take their maximum. This tests all possible optimal segments. Discard widths at least $\pi$ once a shorter solution exists. All order comparisons use the determinant sign in $\mathbb Z[\sqrt3]$ on the canonical half-circle, then the wrap count. To compare widths below $\pi$ maximize their cosine. For the stated threshold check positivity and twice the squared cosine against one. No grid or rounded angle enters that check. The archived triple and pair choices thus include both constructive fits and an exhaustive negative test.

## No fixed number of stations can certify one common rotation

[Try the disappearing interval](sixtyfour/offsets.html) · [Measured transport](campaign64_aperture.md) · [Exact half-circle test](sixtyfour/seams.py) · [All surviving windows](../artifacts/campaign64/seams.json)

The three-station result suggested asking whether some larger fixed number of stations suffices. **For every $n\ge200$ one can use the same two norms 13 and 37 and the same weights $1/4,5/8$ to force all $n$ tests.** Every proper subfamily admits one common zero. All $n$ together do not. Yet two preset zeros, with the choice made after learning the station, suffice even for the continuum of possible calibrations.

### A single small missing interval

Set
\[
 a=\arg(80+192\sqrt3+i(480-32\sqrt3))=45.82267384\ldots^\circ .
\]
For $\pi/8\le\epsilon<a/2$, a single unshifted station accepts every relative reference on the projective circle **except** the open interval centered at zero with length $w=2a-4\epsilon$. The endpoints are feasible. Here is the full finite proof.

A shift window $[l,h]$ from the coupling construction accepts references in $[h-2\epsilon,l+2\epsilon]$. Remove windows containing another shift window, including its translates by $\pi$. The program sorts by exact angles, testing the containment after normalization (the next period also suffices since the windows are shorter than $\pi$). At each norm 12 minimal windows remain with both endpoints increasing. All individual widths are strictly below $\pi/2$. For consecutive windows $[l,h],[l',h']$ their acceptable intervals meet if $h'-l\le4\epsilon$. At 13 all twelve such spans, including the wrap, are below $\pi/2$. At 37 eleven are below $\pi/2$. The remaining pair consists of $[-a,0]$ and $[0,a]$ across the seam. This proves the claimed exception with no fixed choice of matching.

### Sharp decision dates and the price of changing the tolerance

Translate the missing interval by the external quaternion calibration of each station as in the measured test. Use half-angle lifts in $\langle1,i\rangle$ and the same measured aperture construction. All the common boundary readings there remain available. A group is incompatible precisely when these **open** intervals cover the circle. Equivalently every consecutive center gap is strictly less than $w$. It is minimally incompatible precisely when deleting any center leaves a gap at least $w$, or equivalently each sum of two adjacent gaps is at least $w$. Therefore the possible sizes of a minimal obstruction at fixed tolerance are exactly
\[
                        \pi/w<n\le 2\pi/w .
\]
Necessity follows by summing gaps and adjacent gap sums. Equally spaced centers prove sufficiency. At a fixed tolerance there really is a finite bound. Allowing tolerance to approach saturation removes it.

For the stated $n$ take $w=3\pi/(2n)$ and $\epsilon=a/2-3\pi/(8n)$. This is in range since the exact cosine of $2a$ is below $-1/40$ and $3\pi/400<1/40$. With all stations installed each angle fails somewhere. Remove any station and its own center now works. Both inequalities are strict, so sufficiently small perturbations preserve the example, including calibrations approximated by rational points on the unit circle. Conversely two references separated by $\pi/2$ cannot both lie in the same forbidden interval. Thus testing all but one station can fail to certify a common choice even when one late selection bit would solve the decision everywhere. In the [physical cut experiment](campaign64_waves.md) the two-history comparison is returned to a **fixed** finite list of states. There each indispensable test must exclude a distinct available state. Continuous choice of origin is what allows the present construction to grow without increasing the number of rays.

### Return to the price of synchronized choices

The [multiple carry circles](campaign64_tori.md) ask for a different timing test. Install a menu before disclosure. Now receive **$r$ station names together** and choose one menu entry to satisfy all of them. At the evenly spaced obstruction above, with $1\le r<n$, the exact menu size is
\[
                              r+1.
\]
Every preset angle fails at some station, so $r$ presets can be defeated by naming one failure of each and padding to $r$. Conversely choose the centers of any $r+1$ stations. Each such preset fails only at its own station. This also proves the same result for $r$ independent channels with a single synchronized menu index and a different angle allowed in each coordinate of an entry. To defeat a menu of size at most $r$ target each entry on a separate coordinate. The single-angle diagonal construction still works. For the entire continuous family the proof persists exactly when $(r+1)w\le\pi$ for a common-angle menu of size $r+1$. If two of the $r+1$ choices are closer than $w$, a single interval kills them both, and otherwise no station kills two. In the independent-channel problem the diagonal construction remains sufficient in this range.

Thus with $n-1$ disclosed names one must buy **all $n$ choices**, although a single disclosed name needs only two. With $n$ simultaneous distinct names no common angle exists. With $n$ independent channels a product menu still exists. This is a sharp separation between paying for more alternatives and changing what may be chosen independently.

### At exactly $n$ independent channels the extra cost is unbounded

Let $M_n$ denote the independent-channel price with the same $n$ calibrations and $n$ channels. A preset in any coordinate fails at least one name. Replacing it by that center can only help, since that center fails exactly that name. Thus each coordinate partitions the menu indices into at most $n$ blocks of failed entries. A demand chooses one block per coordinate. It defeats the whole menu iff the chosen blocks cover every index.

There is an immediate upper bound $2n$, by using separate menus for $n-1$ and one channels and taking their product. In the other direction **$M_n-n$ tends to infinity**. Here is a quantitative proof with no asymptotic randomness.

Suppose $n+q$ entries suffice for fixed $q\ge2$. Split each coordinate partition into exactly $n$ nonempty blocks. This only makes the adversary weaker, since every selected subblock lies in an original one. In each partition the nonsingleton blocks have total excess $\sum(|B|-1)=q$ and their union has size at most $2q$. Pad each such union to size $2q$ with private dummy symbols. Set $t=q(2q)^{2q}$. If
\[
                        n>(2q)!\,(t-1)^{2q},
\]
there are $t$ unions with the same pairwise intersection $C$. Indeed for sets of size $k$ one can take $t$ disjoint sets or a maximal disjoint list meets all sets in at most $k(t-1)$ elements of its union. One such element belongs to more than $(k-1)!(t-1)^{k-1}$ sets. Remove it and induct, restoring it to the common intersection. The size-zero case permits repeated sets, which are counted by their coordinate labels.

Order each such union with $C$ first in the same order, then its private elements. Give each nonsingleton block a distinct number from 1 through $q$ and each dummy number zero. There are at most $(q+1)^{2q}$ patterns. At least $q$ coordinates have the same pattern. Choose every nonzero block label once, each in a different one of those coordinates. The selected blocks are disjoint, since their core parts are disjoint and the remaining parts are private. If $b$ labels occur, these $b$ choices cover $b+q$ indices. The other $n-b$ coordinates can name one remaining index each. This defeats the proposed menu. The case $q=1$ already fails by choosing a pair first.

For a small explicit lower bound, $q=2$ fails whenever $n\ge4$. A triple in one partition would suffice for the adversary. Otherwise there are two disjoint pairs per partition. Two disjoint pairs from different partitions would again suffice. So both pairs of every other partition must cross both pairs of the first, forcing different perfect matchings on the same four indices. There are only three. Hence $n+3\le M_n\le2n$ throughout the angular examples. In contrast, if each channel may select its own entry independently, a two-entry menu per channel always suffices. The common index has produced a new growth question even with the two underlying norms unchanged.

## The excess is asymptotic to the logarithm

With the same discrete calibrations and one index for all $n$ channels,
\[
                 M_n=n+(1+o(1))\log_2 n.
\]
Here is a self-contained argument. It uses no approximation of an angle once the single-failure centers have been certified.

### A menu with a small shared part

Let $k$ be least with $\binom{2k}{k}/2\ge n$. Reserve $2k$ entries and choose a different unordered partition into two equal halves for each channel. Assign the two halves to the centers of stations 0 and 1 in that channel. Add $n-2$ entries, each using its own remaining center on **all** channels.

If any station numbered at least two was not requested, use its entry. Otherwise at least $n-2$ requests have been spent on those stations. At most two requests can strike the shared part. Two halves from distinct partitions cannot cover it, since they would be complementary. Use a surviving entry. The central coefficient is at least $4^k/(2k+1)$ by averaging, hence $2k-2\le\log_2 n+O(\log\log n)$.

For 300 stations take twelve shared entries, giving **310 choices**. [Construct and decode the menu](sixtyfour/menus.py) · [Check every pair of halves](../artifacts/campaign64/menus.json). This method returns a restriction in the other direction. With $n-2$ common singleton failures and two parts on every channel, all four intersections of two different bipartitions must be nonempty. Otherwise two requests cover the shared part, and the remaining requests cover the singletons. Identical partitions are impossible. Thus even allowing unequal halves, a shared part of size $m$ needs at least $n$ distinct unordered bipartitions and $m\ge1+\log_2(n+1)$. The restriction to that design matters.


### The matching lower bound

In fact
\[
                   M_n=n+\log_2 n+O(\log\log n).
\]
Here is the lower bound without the common singleton assumption. Assume $n+q$ entries work, with $1\le q\le n$. Split each channel partition into exactly $n$ nonempty blocks as before. Call the channel its color. The nonsingleton blocks of each color are disjoint, with total excess $\sum_B(|B|-1)=q$. Together they occupy at most $2q$ entries. If $b$ blocks of distinct colors cover $q+b$ or more entries, the adversary finishes using at most one remaining color per remaining entry. Thus **every** such choice falls short.

First concentrate the blocks near a small subset of entries. Greedily choose a block of a fresh color maximizing the number $d_j$ of new entries covered. Stop when that number is at most one. Let $K$ be the number of choices, $E_i$ their union through choice $i$, and $r_i=q+i-|E_i|$. We have
\[
  r_0=q,\qquad r_{i+1}=r_i-(d_{i+1}-1),\qquad r_i\ge1.
\]
In particular $K\le q-1$, so there are unused colors. Put $d_{K+1}$ equal to the terminal maximum. For some $i=O(\log(q+1))$ we have $d_{i+1}\le r_i/5+1$, since until then each step multiplies $r_i$ by less than $4/5$. Also $|E_K\setminus E_i|\le2r_i$ because each new count through $K$ is at least two. Every block of every unused color has at most $r_i/5+1$ entries outside $E_i$ and at most one outside $E_K$.

Count the possible projections $A=B\cap E_K$ of nonsingleton blocks of unused colors. There are at most
\[
 P=2^{|E_i|}\sum_{0\le h\le r_i/5+1}\binom{2r_i}{h}
 \ \le\ 8\cdot 2^{q+i}.
\]
Indeed the second group contributes at most $r_i/5+1$. Weighting by $(1/8)^h$ bounds the sum by $8[8^{1/5}(9/8)^2]^{r_i}\le8\,2^{r_i}$.


Here are two ways to finish. Both discard the greedy choices and their colors.

* **Incidence only.** Fix a nonempty projection $A$ and separate blocks according to whether there is an extra vertex. In the case with none, mark all colors supplying this block if there are fewer than $q$. In the other case each color supplies at most one extra vertex for this $A$ by disjointness. If there are fewer than $2q$ distinct possibilities, mark all colors at every possible vertex supplied by fewer than $q$ colors. At most $2q^2+q$ colors are marked per projection. All projections are nonempty because a block has at least two vertices.
* Suppose an unmarked color survives. Start with all its nonsingleton blocks. Replace each in turn by a block of the same size and projection, using a fresh color at each step. Either at least $q$ colors supply the identical block, or at least $2q$ different extra vertices are available in distinct colors. In the latter case fewer than $q$ colors have been used and fewer than $q$ extra vertices must be avoided to keep the other blocks disjoint. Thus the replacements give disjoint blocks of distinct colors with total excess $q$, a contradiction.
* **Exterior powers.** Alternatively give index $j$ the vector $(1,j,\ldots,j^{2q-1})$ over the rationals. Replace each nonsingleton block by the exterior product of its vectors in increasing order. Any list of blocks of total size at most $2q$ has nonzero product precisely when they are disjoint, by the Vandermonde determinant. For each projection the span has dimension at most $1+2q$ by linearity in the one possible extra vector.
* Take a basis from the available block products and remove **all colors used**. Repeat $q$ times. If any color remains, start with all its nonsingleton blocks, whose product is nonzero. Replace each by a block from a different round. The original block vector lies in the span at every round. By multilinearity some basis term of the same degree keeps the product nonzero at that replacement. Again the final blocks are disjoint and of distinct colors, with total excess $q$.

Consequently $n\le K+(2q^2+q)P\le 2^q\,\mathrm{poly}(q)$. Together with the upper bound this proves the estimate. The two controls in the proof have different jobs. Greedy coverage alone need not hit the target. It makes the space for the subsequent exchanges small.

### A finite check at 300

Five extra entries cannot work at 300. Assume $q=5$ (shorter lists could be padded). Keep one largest nonsingleton block of each color aside. The others have size two or three. There are at most four pairs and at most one triple left in each color. If a triple remains, its color contains two blocks of size at least three, and the total size of the nonsingletons is at most eight.

First extract four successive bases from the pair vectors in dimension ten, deleting the colors used each time. This uses at most $4\binom{10}2=180$ colors. Then from the remaining colors extract one basis for the triples in dimension eight, using at most $\binom83=56$ colors. An untouched color survives since $236<300$. Start with it and keep its largest block fixed. If it has a remaining triple, replace that triple first in dimension eight. Disjointness persists in dimension ten, so now replace the remaining pairs, one per earlier basis. This produces the forbidden disjoint choice of excess five. The proof works also if one or more bases were empty, since in that case no corresponding replacement is needed.

Consequently the unrestricted price at 300 lies in **306–310**. In the design with 298 common singletons and two parts on every channel, 310 is exact. The two orientations of each bipartition give 600 subsets of the shared part with no containment by the four-intersection condition. An antichain on eleven points has size at most $\binom{11}5=462$, by counting initial segments of a uniform permutation. Hence twelve shared entries are necessary. The second-order term in the general estimate remains open here.


### An exact formula for the two shared groups

The upper construction improves at odd shared sizes. With $m$ shared entries and $n-2$ identical singleton groups on every channel, the maximum possible channel count $n$ is
\[
             \binom{m-1}{\lfloor m/2\rfloor-1}.
\]
Take $m\ge4$, $k=\lfloor m/2\rfloor$. For each partition keep one smaller part, choosing either at equality. These are pairwise intersecting with no containment, by the four required intersections. Push each smallest size $j<k$ up to $j+1$ by assigning distinct supersets. This is possible since every subfamily of $u$ such sets has at least $u(m-j)/(j+1)\ge u$ immediate supersets by double counting, so the matching condition holds. The new sets remain incomparable with the untouched larger ones because an inclusion would already have contained an old smaller set. Intersections persist.

To bound the resulting intersecting family of $k$-sets, arrange the $m$ elements in a random circle. At most $k$ members can be intervals. Indeed around one interval starting at zero all other starting positions that meet it are among $-(k-1),\ldots,k-1$. The positions $j$ and $j-k$ for $1\le j<k$ give disjoint intervals, so at most one per pair is possible. Each set appears with probability $m/\binom mk$, which proves the bound by averaging.

For equality take every $k$-set containing one chosen point, together with its complement as the other part of its partition. Any two chosen sets intersect, differ in both directions and leave a point outside their union. This is precisely the required condition. The [constructor](sixtyfour/menus.py) uses the least $m$ in this sharper formula. At 200 channels eleven shared entries suffice, for 209 total. The 300-channel construction is unchanged. Central binomial estimates give $n+\log_2 n+\tfrac12\log_2\log_2 n+O(1)$ **in this restricted family**.
