# A witness before the seam moves

[Integer questions 4 and 5](campaign58_plan.md#six-integer-questions) · [Prediction and controls](sixty/north.md) · [Geometry of Context](context/README.md) · [Whole interpolation receivers](campaign60_north_strip.md) · [Long strips](campaign60_north_long.md) · [Sharp degree onsets](campaign60_north_height.md) · [Exact all-precision law](campaign60_north_drop.md) · [Digit classification](campaign60_north_digits.md) · [Evidence](../artifacts/campaign60/north.json) · [Tests](../test_composition60_north.py)

Three tasks on the same integer observations have different answers. The [degree study](campaign60_north_digits.md) also gives an exceptional set described by eleven possible base-five prefixes. The two polynomial contracts have the same maximum least degree across all strip lengths, despite having different first attaining lengths. Both fall one below the universal ceiling at $(16/3)\log_5 P+O(1)$ precisions through $P$.

* **Which words remain possible?** At one future date, varying a signed seam can cost twice the memory of varying a tolerance. Both memory curves below are sharp up to a bounded number of bits.
* **Can the observer commit to an actual witness?** Even access to every individual yes or no can lose this answer. With enough past, every possible seam must be named to make the commitment, even when every word under consideration works throughout the continuous seam interval.
* **Can the observer commit to an integer polynomial?** On the original 25 rings, 3,183,616 messages suffice and are necessary at precision four. The last ring has identically zero ordinates at this precision but almost always forces all five of its cuts to be retained. On 3,404 contexts of the digit controller, sending the answer table takes six names and sending enough information to realize it by common polynomials takes fifteen.

## One future report at a variable seam

[Radial records](sixty/north_rights.py) · [LIX finite lifts](campaign59_renewals.md#a-common-prefix-on-the-actual-odd-ray) · [Longer future with the old seam](campaign60_observations_transport.md)

Keep the ordinary strict histories of $n$ samples on the all-odd ray, two odd shortcuts per sample. Use the actual moving coordinate $x=2r-\sqrt{N+1}$ and $h=r\bmod4$. The arithmetic guard remains one. Each transition obeys

$$
 x'=3x/2+d,\qquad d\equiv 2h'-3h\pmod4.
$$

Before disclosure use $|x|<1$. Set $H=1/(4·2^b)$ and let $s$ range over the $2^{b+1}+1$ multiples of $H$ in $[-1/4,1/4]$. The receiver stores the history before learning the question. It must decide feasibility of a given next letter under either the shift law $|x'-s|<1$ or the wider law $|x'|<1+|s|$, priced separately. For each experiment also test a changed successor rule that forbids an odd immediately after an odd from disclosure onward. The logarithm of the number of distinct answer vectors, rounded up, is the exact number of fixed-width bits. A differing answer forces distinct states and the vector index is sufficient.

**Theorem.** Uniformly for $n\ge1,b\ge0$, with or without the successor restriction,

$$
\begin{aligned}
 W_{\rm shift}&=\min\left(n,2b,b+\frac{n-b}{\log_2 3}\right)+O(1),\\
 W_{\rm wide}&=\min(n,b)+O(1).
\end{aligned}
$$

The intermediate slope matters. Reaching the full two-threshold price requires roughly $(1+\log_2 3)b$ past dates. Varying the admissible successor really changes which questions can be asked. At this single deadline it leaves the leading memory law unchanged. The [longer deadline](campaign60_observations_transport.md) can have a linear guard gap.

Here are complete finite counts of answer vectors at $n=8$. Interning the final residue and all open intervals leaves 2,096 records before the new question. A response to an even or an odd letter determines the other response of the same parity.

| $b$ | Shift | Wider | Shift with ban | Wider with ban |
|---:|---:|---:|---:|---:|
| 0 | 19 | 5 | 24 | 7 |
| 1 | 47 | 7 | 56 | 10 |
| 2 | 87 | 11 | 102 | 16 |
| 4 | 215 | 35 | 272 | 52 |
| 6 | 477 | 117 | 394 | 97 |

For one future date widening is the union of the two opposite shifted answers. At two dates this shortcut already failed on [80 of 228](campaign59_renewals.md#a-common-prefix-on-the-actual-odd-ray) histories. The new implementation rounds each open component's seam window strictly inward to the grid. It checks lengths one through eight and stores all five resolutions.

### How many thresholds survive?

Use $\beta=2/3$. By the [two-component bound](campaign57_rights.md#an-exponential-count-from-one-exposed-endpoint) there are $O(2^n)$ ordinary records. If there are two open intervals they are in opposite outer halves. All ends are clips $\pm1$ or surviving images of clips. At age $k\ge1$ from a prescribed clip the possible locations are the $2^k$ odd numerators over $2^k$ inside $(-1,1)$, each with a unique displacement string. Indeed every forward step has two choices. Going back, the numerator equation $z_i=3z_{i-1}+2^i d_i$ fixes the displacement modulo three among three consecutive possibilities with interior parent, and the original clip fixes the first displacement. The prescribed final residue then determines the letters backwards.

At an odd last letter the two displacements $+1,-1$ ask for points respectively below and above $\beta s$. At an even last letter put $y=3x/2$. The alternatives are inside $(s-1,s+1)$ for displacement zero or strictly outside its closure for displacements $\pm2$. These are all the possible translations under the stated strict bands. With one open interval, two ends suffice. With two, write their scaled intervals as $(a,c)$ and $(e,g)$, in increasing order. The inside answer fails only for $1+c\le s\le e-1$, the outside answer only for $g-1\le s\le1+a$. These two failure ranges cannot both be nonempty. The answers therefore need at most two end positions relative to a constant number of translated seam grids. The number of vectors is $O(2^{2b})$. At zero seam some letter is possible by openness. Under widening that letter stays possible and only the other parity may switch, giving $O(2^b)$ choices. The ban can be applied afterwards with the last parity.

### Why the intermediate slope is smaller

Suppose two selected ends have ages $k,k+j$ with $0\le j\le n-1-k$. At fixed $k$ one can name the younger end exactly and the other to grid accuracy, using $O(2^{k+b})$ possibilities in total, independently of the older age. A sharper second count at the same $k$ is $O(2^n\beta^k)$.

To see it, trace the two ends from the younger clip. Initially the older point is on the age-$j$ grid. Once the paths are in distinct components they cannot merge, by injectivity and disjoint images at a fixed residue transition. Let $t$ be the length of the final portion beginning with their split, zero if none, and $k$ if already separate. The first $k-t$ steps have the same translations. Their separation at the recent clip was at least $2^{-j}$ and therefore

$$
 2^{-j}\le 2\beta^{k-t}.
$$

There are $O(2^{k-t})$ possibilities for the first portion of the younger path. A split uses the two opposite translations of magnitude two. As long as both components survive afterwards, every displacement is even since an odd one rejects one outer half. At a transported dyadic end there is at most one even choice staying inside. It is zero below magnitude $2/3$ and the inward two above it, with no possible tie. Thus the younger path determines the translations on the other path too, equal for zero and opposite at a two. This also applies if already separate at the recent clip.

Given these translations the older point at that clip is constrained by its final position to an interval of length $2\beta^k$. This gives $O(1+2^j\beta^k)$ possibilities. The product bound is

$$
 O\big(2^{k-t}(1+2^j\beta^k)\big)
   =O\big(2^{k+j}\beta^k(3/4)^t\big).
$$

Sum geometrically over $t,j$. Now sum $\min(2^{k+b},2^n\beta^k)$ over $k$. The terms increase geometrically up to the crossing at $(n-b)/\log_2 3$ and decrease geometrically afterwards if $n\ge b$. A single selected end takes $O(2^b)$ possibilities. The state bound alone covers $n<b$. This proves all upper bounds.

### Getting both thresholds on physical histories

A single end already realizes $\min(n,b)+O(1)$ bits for both laws. Take a left end propagated from $-1$ for $\min(n-1,b)$ steps to a positive odd grid point below $1/8$, with final letter 1. It is an inner end so there is no second component. Asking for an even successor tests displacement $+1$. As $s\ge0$ varies, the yes threshold locates the left end to spacing $\beta H$. This works under the ban. Pad with initial zero displacements, which send the full starting interval onto itself.

For the other regime put
$$
 k=\left\lfloor\min\left(b,\frac{n-b}{\log_2 3}\right)\right\rfloor-3,
 \qquad j=b+\lceil k\log_2(3/2)\rceil .
$$
Only $k\ge12$ is needed, since otherwise the one-end bound suffices up to an absolute constant. There is room for $2+j+k$ dates. Use $\delta=1/128$ and $B=\delta\beta^k$.

Choose a right end $R$ propagated $k$ steps from $+1$ into $(-1/4,-1/8)$. Require room $\delta\beta^t$ below its orbit at each time $t$ steps before $R$. At least fraction $1/16-3\delta$ of the full grid survives. Indeed a boundary strip of width $u$ at a past date excludes at most fraction $u$ by odd spacing, and all prefixes of that age have equally many descendants. The starting clip has room. Independently take a left end $l$ propagated $j$ steps from $-1$ to $(1-B,1-B/2)$ and require room $B\beta^t$ above its orbit for $1\le t\le j$. No failure occurs through eight. If it did, propagating $+1$ with those same last $t$ translations would land within $2B$ of 1, impossible for an odd numerator over $2^t$. The remaining failures remove at most $3B\beta^9 2^j$ by the same uniform count. At least $B2^j/8$ choices remain.

The first suffix thus reaches $(l,1)$. The second carries it to $(R-(1-l)\beta^{-k},R)$. The left and right ends are actual boundaries by the clearances and disjoint images. With both ends inner there can be no other component. This is the [two-end construction](campaign60_observations_transport.md) with unequal depths. Append displacement $+1$, from letter 1 to letter 0. Now the entire interval lies in $(1/2,5/6)$. The two successor tests separately locate the left and right ends through comparison with $\beta(1+s)$ using displacements zero and $-2$. The last letter is even, so the ban changes neither. Distinct right ends before the appended step are spaced at least $2^{1-k}$, and for fixed right end the left ends are spaced at least $2^{1-j}\beta^{-k}$. Both exceed the test spacing even before the last expansion. This yields $\Omega(2^{k+b})$ vectors and completes the proof.

All positive open cylinders here and below have actual finite integer witnesses. Solve $3r_i=2r_{i+1}-d_i$ backwards successively modulo larger powers of two. Take a large initial radius in that progression and round the intended $(2r_0-x_0)^2$ to a multiple of $4^m$ for $m$ transitions. Both that multiple and its next neighbor in the progression of multiples, each minus one, give the desired odd starts for sufficiently large radius by strictness. Their final difference is $9^m$. Other intermediate public phases are unconstrained. There is no infinite orbit conclusion.

## The reverse price of an actual trajectory

[Grid cuts and physical starts](sixty/north_gaps.py) · [Finite enumeration](sixty/north_rights.py)

Now a sender knows the seam alone. The observer knows the history and the requested next letter. Require one actual start and radius sequence for every request that is individually possible at **every** seam, using only the sender's label. Keep the same witness throughout that label. The observer thus has the whole past here, and the price is for knowledge moving in the opposite direction.

Already the histories 00 and 20 have identical individual answers at **all** shifts for the four possible next letters. For the next letter 0 the first history can use zero displacement throughout. The second has a split into $(-1,-1/2)$ and $(1/2,1)$. The final displacement is zero. Its magnitude exceeds $3/4$, so it cannot pass both extreme shifts. Each shift works separately. This is the first such failure. With a one-letter history every request has a common witness. The archive checks both signs by integer squares, gives starts on both sides and repeats the experiment for two future dates. A common path at the two extreme shifts is exactly a path with the future strict band reduced to $|x|<3/4$ at every future date.

| Past length | Future length | Fails one or both extreme shifts | Both work, different witnesses needed | Common witness |
|---:|---:|---:|---:|---:|
| 1 | 1 | 0 | 0 | 16 |
| 2 | 1 | 0 | 4 | 60 |
| 4 | 1 | 200 | 24 | 688 |
| 2 | 2 | 40 | 68 | 148 |
| 4 | 2 | 1,560 | 588 | 1,500 |

For a single future date and a fixed path through a past component and final translation, feasible seams form an interval wider than two before clipping. It covers a prefix, a suffix, the whole grid or nothing. Any covered subset admits a **common** witness on this path. Intersect the open range of final coordinates with the bands at the two extreme seams of that subset. They meet pairwise and therefore jointly. Apply the finite lift.

For a request individually possible everywhere without a common path, let $p$ be the last grid index attainable by a prefix and $q$ the first by a suffix. Then $q\le p+1$. Each label can be enlarged to its interval hull, and overlapping hulls can be trimmed into a partition without increasing their number. The partition needs a cut after an index in $[q-1,p]$ for every such request. This is sufficient too. Choose the smallest remaining right endpoint, remove the intervals hit and repeat. The responsible intervals are disjoint, proving optimality. The exact message counts for past lengths one through eight are $1,2,2,2,2,3,3,3$ at every tested $b=0,1,2,4,6$.

### Every gap can force a cut

**Theorem.** For $n\ge 11b+300$ exactly $2^{b+1}+1$ labels, or $b+2$ fixed-width bits, are needed. This holds even with the odd successor ban, even if the request must work separately at every **real** seam in the interval, and even for the single next letter 0. The length bound is sufficient. Its first attaining length remains open.

Fix a gap from $pH$ to $(p+1)H$. Arrange that the interval just before the last past transition is $(-N,P)$, where
$$
 U=9P/4-2\in H(p+3/4,p+7/8),\qquad
 V=2-9N/4\in H(p+1/4,p+1/2).
$$
Here $7/9<P,N<1$. Split by the displacements $-2,+2$ into the last past letter zero. Ask for the next zero. Only final displacement zero works. The path from the positive side accepts exactly $s<U$ on our seam domain, and the other accepts $s>V$. There is continuous overlap but neither side reaches both adjacent grid points. This request forces that particular cut.

For existence take $q=k=3b+64$, $\lambda=\beta^q$, $B=2\lambda\beta^k$ and $j=\lceil\log_2(1/B)\rceil+b+12$. Use the previous two-end construction. First select $R=\lambda P$ at age $k$ with room $2\lambda\beta^t$ below the path. Then select $l=1-B(P+N)/2$ at age $j$ with room $B\beta^t$ above it for all earlier times. The exact inner interval becomes $(-\lambda N,\lambda P)$. Apply $q$ zero translations to expand it to the desired $(-N,P)$ without clipping. With the split the past has $2+j+k+q\le11b+300$ letters. Zero padding at the start permits every greater length.

Here are the rounding details for **every** gap. Each selection is in an interval of width $w H/36$, with $(w,m)$ respectively $(2\lambda,k)$ and $(B,j)$. Before exclusions it has at least $wH2^m/72-1$ odd grid points. Use $T=\lceil7b/4\rceil+32$. At $1\le t\le T$ a clearance failure would put a propagated opposite clip within $3\lambda$ of zero for the first choice or $2B$ of one for the second. Both distances are below $2^{-T}$, impossible by odd parity. Later exclusions remove at most $3w\beta^T2^m$. Here $3\beta^T<H/144$ and $wH2^m>144$, so a choice remains. This proves necessity. Naming the seam suffices by the promise.

The verifier constructs all **126** adjacent gaps for $b=0$ through 5, at respective lengths 216, 227, 237, 248, 258, 269. It propagates the actual full interval unions and records both odd numerators. It also checks two distinct pairs of positive odd starts on the two sides of the gap $[0,1/128]$, and a control pair working across all seams at the same deadline. For a single sender required to work at **all** lengths on the real seam interval, distinct seams always need distinct names by inserting a whole dyadic gap between them.

## Transfer and next tests

The clipping construction explains a loss in the [four physical edits](campaign60_north_strip.md). Projecting all paths to separate yes answers forgets whether the same witness can serve two contexts. Replacing trajectories by Newton coefficients predicts an extra message even when all individual answers coincide. In reverse, merging polynomial placements suggests retaining the entire common witness obstruction at a pair of seams. The explicit two-letter tie and the forced gaps show precisely why the old answer vector can fail. The radial intervals give an ordered family of certificates. The 25-ring experiment instead needs interacting residues, where a zero-valued ring can block a merge.

Next test whether the shortest past forcing every cut has a sharp slope in $b$. Return the same question to the polynomial experiment by limiting the degree before the seam is learned and pricing the first new advice bit. In reverse, test two future radial dates with independently chosen seam shifts. Compare a separate common witness for every pair of corners against one for all four. For one shared scalar shift, a witness for the two extremes automatically works between them. Keep the path and both integer starts in every positive certificate.

To reproduce the joint panel run `python -B -m composition.sixty.north --out north.json` with C++17 and the campaign archives present. The [native price](sixty/north_price.cpp) and [degree](sixty/north_degree.cpp) routines build in a temporary directory. The [test suite](../test_composition60_north.py) exercises independent controls.

## Research omissions and constraints

### Policy restrictions

None in these two assignments.

### Interrupted investigations

An early unpaced pilot of the fair-price search exceeded its intended short runtime and was stopped. A second Python implementation hit its explicit pilot limit. The compiled solver uses variable relabeling and a paced queue. Both fresh runs finished on the full stated population and gave identical archives.

### Mathematical obstacles

The exact first lengths in the full grid advice result and the sharp multi-date analogue remain open. The 25-ring advice optimum concerns precision four. General strip bounds appear in the [long receiver](campaign60_north_long.md). The [digital classification](campaign60_north_digits.md) applies to the cubic ordinate. Changes of ordinate and degree-constrained advice remain open.

### Technical limitations

The native price verifier accepts these populations of up to twenty Boolean inputs and minimal obstructions of size at most six. The full finite census tabulates degrees through precision five. The [exact law](campaign60_north_drop.md) at arbitrary precision concerns worst degrees over all strip lengths. It uses sparse requested sites on large strips. The first attaining length remains open past five digits.

### Scope deviations

The new seam laws vary only after disclosure, retaining the actual common past. The two-date commitment census concerns the opposite extreme shifts. The all-resolution asymptotics concern one date. The exact advice task promises individual feasibility on every cut. It does not impose a probability law on cuts or charge construction time for the witness.
