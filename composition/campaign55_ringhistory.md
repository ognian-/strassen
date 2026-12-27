# When can the radii come from one history?

[Four-coordinate theorem and conventions](campaign55_radius.md) · [Clocks](campaign54_cuts.md) · [RDIC decision test](campaign54_maskreplay.md) · [Algorithm](fiftyfive/ringhistory.py) · [Certificates](../artifacts/campaign55/ringhistory.json)

The finite theorem left two issues. Which additional readings can coexist, and do four coordinates still suffice in dimension at an infinite horizon? The answers depend on whether we allow a finite exceptional start and how quickly we discount a late observation.

## One test for all the finite gaps

Fix a shortcut prefix long enough to specify the requested dates on either clock. Put $x_i=n_i-c+1,\ S_i=\sqrt{x_i}/2$, so the observed radius $r_i$ is the nearest integer to $S_i$, ties downward. Require $n_i\ge c$ on the tested path. Group dates by the two parities of the odd operation count $s_i$ and halving count $e_i$. For the first date $j$ of a group and every date $i$ in it,
$$
 p_i=3^{(s_i-s_j)/2},\qquad q_i=2^{(e_i-e_j)/2},
 \qquad q_i^2 x_i=p_i^2 x_j+D_i .
$$
Here $D_i$ includes the shift of centre. The [prefix recurrences](campaign55_radius.md#1-why-the-number-of-unbounded-coordinates-stops-growing) determine it exactly. In the program the stored offset is $D_i-(p_i^2-q_i^2)(c-1)$. Denominators $q_i$ strictly increase in a group since no two odd operations can occur without a halving.

**Criterion.** Prescribed integer gaps $h_i=q_i r_i-p_i r_j$, including $h_j=0$, occur together for arbitrarily large genuine starts on the prefix precisely under the following two tests in each group.

1. Choose one integer $R$ with $p_iR+h_i\equiv0\bmod q_i$ for all its dates. If $r_i\bmod M_i$ is also specified, require $(p_iR+h_i)/q_i$ to have that residue. All $M_i$ can be powers of two of different sizes.
2. There must be a common point of the open intervals
$$
     \left(\frac{h_i-q_i/2}{p_i},\frac{h_i+q_i/2}{p_i}\right).
$$

For necessity write $\theta=S_j-r_j$. Then
$$
 |q_i S_i-p_i S_j|\le |D_i|/(4p_i S_j).
$$
A limit of $\theta$ lies in every closed interval. Their intersection cannot be a singleton. Indeed for any common congruence representative $R$, adding $R$ to an endpoint gives $q_i(2r_i'\pm1)/(2p_i)$ with $r_i'=(p_iR+h_i)/q_i$ integral. Such endpoints at different dates have different binary valuations.

For sufficiency choose an interior phase $\theta_j$ for each group. Take a common power of two $Q$ divisible by all the $q_iM_i$ and by the starting address modulus. For the group of date zero let $r=R+Qm$. Take a label in the required starting residue within $Q$ of $4(r+\theta_0)^2+c-1$. Then
$$
 S_l=\alpha_l(r+\theta_0)+O(1/r),\qquad
 \alpha_l=\sqrt{3^{s_l}/2^{e_l}}.
$$
This varies the position inside the initial ring. A fixed side parameter as in the pilot would constrain $\theta_0$. For the other first dates, $S_j/Q$ approaches a translate of $m\alpha_j$ modulo one. The distinct square classes give joint density by the [pilot Fourier argument](campaign55_radius.md#2-why-all-representative-coordinates-can-be-prescribed-together). Thus all $S_j$ can be made arbitrarily close modulo $Q$ to their respective $R+\theta_j$ simultaneously at arbitrarily large $m$. The strict interval margins and the displayed error bound ensure exactly the requested rounded values modulo the moduli and exactly the requested gaps.

**Finite exceptions can change the price.** Put $P=\max_i p_i$ and $B=\max_i|D_i|/p_i^2$ in a group. If the intervals fail after the congruence test, two endpoints are separated in the wrong order by at least $1/(2P)$ since all $p_i$ divide $P$. The real correction moves each by at most $B/(4 S_j)$. Hence $S_j\le PB$. By $n_0\le 2^j n_j$ it suffices to check genuine starts through
$$
   \max_{\rm groups} 2^j(4P^2 B^2+c-1).
$$
Groups with $B=0$ need no such check. The prefix fixes one starting progression. A direct scan in this finite range completes an exact yes or no test, including for different prescribed gaps or residues.

## Minimum supplementary information

Disclose the prefix, clock, centre and first radius of each class modulo a fixed $M=2^b$. Require the other residues at a specified list of dates. The encoder has the entire genuine path. For each public reading, the minimum number of supplementary names equals the following count.

* For each group run $R$ through one period $M\max q_i$, keeping the public residue fixed. On $(R-1/2,R+1/2)$ split at every interior threshold $q_i(2t+1)/(2p_i)$. Take one interior point $y$ per interval and form all required residues of the nearest integers to $p_i y/q_i$.
* Form the Cartesian product over groups, then **union** the vectors of all exceptional starts. Retain the requested coordinates and remove duplicates. The count is for distinct vectors, even when several gap assignments witness the same vector.

This realizes the criterion and every proposed exception is tested literally. Different vectors must be distinguished. Ranking the vectors attains the bound at a public fixed order. The worst fixed width is the ceiling of the binary log of the largest count. This is a message price with a common table, without pricing its construction. For unequal precisions use the common multiple in the first step before projecting. For modulus two there is a simplification. Every parity vector is possible. In increasing order within a group, adding $q_i$ to $R$ translates the current rounded value by the odd $p_i$ while preserving all earlier parities. Start away from thresholds. The required bits are exactly the number of unreported dates when each is queried once.

For modulus four, use **all** $2^L$ prefixes of length $L$ through six shortcuts, and observe dates 0 through $L$ on the chosen clock. Both guards accept every such prefix. On the ordinary clock the last few supplied bits may lie beyond that horizon. These are fixed with the prefix. The following are the largest name counts over prefixes and public readings.

| Dates after start | Shortcut, either centre | Ordinary, centre 1 | Ordinary, centre 2 |
|---:|---:|---:|---:|
| 1 | 1 | 1 | 1 |
| 2 | 4 | 4 | 4 |
| 3 | 16 | 16 | 16 |
| 4 | 64 | 32 | 32 |
| 5 | 256 | 64 | 64 |
| 6 | 960 | 128 | **129** |

At six ordinary dates the change costs one full bit. The all-even prefix with public $(1,1)$ at centre two includes the extra start 640. The 960 maximum on shortcuts is attained on six ones. In the archive each census row gives length, prefixes, all vectors counted with prefix, public groups, vectors contributed only by exceptions, largest scan bound, maximum names and first maximizing prefix. For each final maximum a literal start is supplied for **every** name. The enumeration skips runs of unchanged radii by jumping to the next odd-square boundary in the fixed affine progression.

### A higher-order failure returned to RDIC

On both clocks the first failure of combining single-date answers at fixed public data is at four dates after start. For prefix $0000$ and public pair $(0,0)$ the vector $(0,0,0,0,1)$ is impossible although every coordinate occurs. For centre 1 the **pairwise** test first fails at six with public $(2,0)$ and vector $(2,0,1,0,1,0,1)$ on six zeros.

Centre 2 brings the pairwise failure forward to four. Fix $0000$ and $(3,2)$. The requested continuation $(1,3,0)$ is impossible. The pair on the first and last of these dates is supplied by **32 alone**, whose complete radii modulo four are $(3,2,1,1,0)$. Other paths supply the other pairs. Without this exception the first pairwise failure would again have to wait until at least six since each class contributes at most two nonpublic dates through five and the unrestricted-large-start relation is a product. The change already occurs on a straight run of halvings. Every positive coordinate or pair cited here is replayed with one actual start per complete row in the named groups.

In the language of [piecewise RDIC](campaign54_maskreplay.md), make each request a mask of the named complete rows that answer it correctly. All three pair intersections are nonempty, and the total intersection is empty. A legal order of revelations cannot repair this by changing the underlying path. Returning the whole-intersection test to the geometric problem detects both the failed join and an exceptional feasible pair erased by passing to the asymptotic relation. A permutation of rows within each question separately is an unsafe control.

## The infinite product with a calendar discount

The metric matters even at the level of Hausdorff dimension. Take the inverse limit of finite record closures and restrict the address to $K_C$ as in the pilot. Thus every finite observation must be approximable on one genuine path. No assumption is made that a single positive approximant stays in the chart forever. Let $\tau(w)=|w|$ on shortcuts and $\tau(w)=|w|+\#1(w)$ on ordinary time. Give two addresses at longest common shortcut prefix $w$ distance $2^{-\tau(w)}$. Take the maximum of this distance and
$$
 \sup_{i\ge0} 2^{-i}|r_i-r_i'|_2.
$$
The second factor uses the binary absolute value. Let $Z_k$ be the sum over passing complete shortcut words with $\tau(w)=k$ of
$$
       W(w)=9^{\#1(w)}/4^{|w|}=\alpha_k^4,
       \qquad P=\limsup_{k\to\infty} Z_k^{1/k}.
$$

**Theorem.** For $C\ge10$ and either clock or centre the dimension in this metric is
$$
                   \boxed{4+\log_2 P}.
$$
For instance on the shortcut clock $2.4<P\le2.5$. Thus the dimension **exceeds five**, whereas every finite projection with the initial binary address has dimension at most five. On ordinary time $1.5<P\le(1+\sqrt{145})/8$. These bounds follow from the complete alphabet and the admissible prefix code $1,011$ respectively. For example the sum of $W(w)p^{-\tau(w)}$ on that code exceeds one at $p=2.4$ or $1.5$ respectively and hence just above it. Arbitrary concatenations pass by testing terminal height ten. The complete alphabet gives sums exactly one at the stated upper endpoints. The certificate gives the exact $Z_k$ through 16 for 70 and 94. The argument below concerns the full limit superior.

**Upper bound.** Apart from countably many literal infinite records, every finite observation on a point of the inverse limit can be matched at arbitrarily large starts. Otherwise a finite list of starts would contain matches at arbitrarily fine and long tests, giving the point itself. At precision $2^{-k}$ use a complete word first reaching date $k$ at date $n=k$ or $k+1$. The guarded inverse update on any subword has slope at most $C$ by its value at one. Thus $\alpha_i/\alpha_n\le\sqrt C$ and $1/\alpha_j\le\sqrt C$ up to absolute factors for cuts in a partial odd step. Since also $\alpha_n$ is bounded below, $1+p_i/q_i=O_C(\alpha_n)$.

Choose at most $2^{k-j}$ residues of each representative $r_j$ for $j<k$. They already determine all needed lifted representatives for the rounding test at date $i<k$, since $q_i2^{k-i}\le2^{k-j}$. A single real phase per class, divided at its rounding thresholds, gives at most $O_C(k\alpha_n)$ cells per class. This uses the finite criterion with no small-start exception. Thus at most $O_C(k^4 2^{4k}\alpha_n^4)$ diameter-$2^{-k}$ sets suffice over the word. Sum over the two possible lengths. This gives the asserted upper bound.

**A weighted address measure.** Fix $p<P$. There is a probability on passing addresses with cylinder masses at most $W(w)p^{-\tau(w)}$. To see this give each prefix that capacity. No finite cut covering all paths has total below one. Otherwise choose a prefix-free such cut and parse each address by successive cut words using shift invariance. Stopping at calendar length at least $k$ gives total capacity at most one by multiplicativity. Since the overshoot is bounded by the maximum cut length, each length-$k$ complete word extends to some stopped word with capacity at least a fixed multiple of its own. This would bound $Z_k p^{-k}$ uniformly. The capacity assertion now follows by finite tree recursion, taking the minimum of a node capacity and the sum available below, and then a diagonal subsequence of unit flows.

Take a small $\delta>0$. For $p$ close enough to $P$, a positive-mass subset satisfies the following uniformly for all large $k$. Every interval of $\lceil\delta k\rceil$ calendar ticks among the first $k$ sees all four classes. Here is a quantitative reason. If a class is missed on shortcuts, the parity of $s_i$ at every date of one parity is fixed, so disjoint consecutive pairs of bits align as $00$ or $11$, apart from bounded ends. Their weighted growth rate is at most $\sqrt{82}/4<2.4$. On ordinary time missing a class precludes an internal $11$ since two odd shortcuts visit all four. Reading words without adjacent ones as $0,10$ and an optional final $1$ gives weight sum $1/4+9/16<1$ on the two blocks, hence weighted growth rate at most one. Partial endpoints lose bounded factors only.

Consequently, writing $b<P$ for the relevant avoidance bound and $P'>P$, the total address mass violating the condition at $k$ and $m=\lceil\delta k\rceil$ is at most a constant times
$$
 k (P'/p)^k (b/P')^m .
$$
Indeed split a covering complete word into its two unrestricted outer pieces and a missing-class interval, moving cuts at most one step to complete boundaries. Each outer piece has total weight at most a constant times $(P')^{\rm length}$. Take $P'$ and $p$ close enough to $P$ to sum the geometric tail and discard arbitrarily little mass.

**Lower bound.** Over each retained address choose the four representative dyadic integers independently with uniform measure and four independent uniform phases in $(-1/2,1/2)$. Each finite coordinate $i$ is obtained by rounding $p_i(R+\theta_j)/q_i$ using an integer lift of the representative through the requested precision plus $\log_2 q_i$ bits. Refinement is consistent because changing the lift by a multiple of $q_i$ translates the rounded answer by an integer multiple of $p_i$. Ignore the null set of ties. The criterion puts the resulting record in the inverse limit.

Consider one ball at scale $2^{-k}$. Its address mass is bounded by a constant times $\alpha_k^4 p^{-k}$ using the shared prefix and at most one partial step. Given such an address, each class has a representative by $m$, so the four dyadic costs give conditional probability at most $2^{-4(k-m)}$. Now fix the full dyadic representatives. In each class any two phases consistent with the ball must produce identical rounded **ordinary integers**, using a common lift, at each of its dates through $k-2m-3$. Indeed they coincide at the representative. From equality at the preceding date in that class, the two unrounded values there differ by at most one. The gap to the next date of the class is at most $m+1$, hence the next rounded difference is at most $1+3^{(m+1)/2}$, smaller than the required modulus. So it vanishes. At the last such observation $i\ge k-3m-5$ the phase diameter is at most
$$
       \alpha_j/\alpha_i\le 3^{(4m+5)/2}/\alpha_k.
$$
This follows by bounding each omitted step by $\sqrt3$. Taking four phase probabilities cancels the entire $\alpha_k^4$ in the address estimate. The ball mass is at most a fixed multiple of $2^{-4k}p^{-k}2^{O(m)}$. The mass bound gives dimension at least $4+\log_2 p-O(\delta)$ by summing over ball covers. Let $\delta$ decrease to zero and $p$ increase to $P$.

**Control.** Replacing $2^{-i}$ by $2^{-i^2}$ gives exactly the address dimension plus four. At precision $2^{-k}$ only $O(\sqrt k)$ dates matter. Each of the four phase partitions costs $2^{O(\sqrt k)}$ cells by the same upper argument. Over a radius-$2^{-k}$ address ball this costs $2^{4k+O(\sqrt k)}$ sets, sufficient for arbitrary Hausdorff covers. The lower bound comes from the full product projection in the pilot, extended by compactness to all finite dates. A synchronizing prefix carrying all four classes can be prepended with bounded distortion on the chosen clock. This control isolates why charging an exponentially late reading changes the answer. Real rounding phases that never increase the dimension at any fixed horizon now have enough time to separate.

Run `python -B -m composition.campaign55 ringhistory` and `python -B -m unittest test_composition55_ringhistory`. The finite computation tests actual starts and weighted sums. The infinite dimension result uses the estimates above.
